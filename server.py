"""
Secure File Transfer Server
Receives encrypted files from authorized clients with authentication and logging
"""

import socket
import os
import sys
import struct
from auth import PasswordManager
from crypto_utils import EncryptionManager
from logger_utils import TransferLogger

# Configuration
HOST = "0.0.0.0"
PORT = 5000
CREDENTIALS_FILE = "server_credentials.bin"
RECEIVE_DIR = "received_files"
CHUNK_SIZE = 1024
ENABLE_ENCRYPTION = True

# Initialize components
logger = TransferLogger()
password_manager = PasswordManager()
encryption_manager = EncryptionManager()


def setup_credentials():
    """Setup server credentials if they don't exist"""
    if not os.path.exists(CREDENTIALS_FILE):
        print("⚠️  No credentials found. Creating new credentials...")
        password = input("Enter server password: ")
        password_manager.create_credentials_file(password, CREDENTIALS_FILE)
        print("✅ Credentials created successfully!")


def ensure_receive_dir():
    """Ensure receive directory exists"""
    if not os.path.exists(RECEIVE_DIR):
        os.makedirs(RECEIVE_DIR)


def authenticate_client(conn: socket.socket, addr: tuple) -> bool:
    """
    Authenticate client with password
    
    Args:
        conn: Client socket connection
        addr: Client address
    
    Returns:
        bool: True if authentication successful
    """
    try:
        # Receive password from client
        password = conn.recv(CHUNK_SIZE).decode()
        
        # Load server credentials
        hashed, salt = password_manager.load_credentials(CREDENTIALS_FILE)
        
        # Verify password
        if password_manager.verify_password(password, hashed, salt):
            conn.send(b"AUTH_SUCCESS")
            logger.log_authentication(str(addr), "AUTH_SUCCESS", "Password verified")
            print(f"✅ {addr} authenticated successfully!")
            return True
        else:
            conn.send(b"AUTH_FAILED")
            logger.log_authentication(str(addr), "AUTH_FAILED", "Wrong password")
            print(f"❌ {addr} authentication failed!")
            return False
    
    except Exception as e:
        logger.log_error(f"Authentication error: {str(e)}", str(addr))
        conn.send(b"AUTH_ERROR")
        return False


def receive_file(conn: socket.socket, addr: tuple, encrypted: bool = False) -> bool:
    """
    Receive a file from client
    
    Args:
        conn: Client socket connection
        addr: Client address
        encrypted: Whether file is encrypted
    
    Returns:
        bool: True if file received successfully
    """
    try:
        # Receive filename
        filename = conn.recv(CHUNK_SIZE).decode()
        
        if not filename:
            return False
        
        # Receive file size
        size_data = conn.recv(8)
        if len(size_data) < 8:
            return False
        
        file_size = struct.unpack('Q', size_data)[0]  # Q = unsigned long long (8 bytes)
        
        # Receive salt if encrypted
        salt = None
        if encrypted:
            salt = conn.recv(16)  # 16 bytes salt
        
        # Prepare filename
        filepath = os.path.join(RECEIVE_DIR, filename)
        
        # If encrypted, receive to temp file
        if encrypted:
            temp_filepath = filepath + ".encrypted"
        else:
            temp_filepath = filepath
        
        # Receive file data
        received_size = 0
        with open(temp_filepath, 'wb') as f:
            while received_size < file_size:
                chunk_size = min(CHUNK_SIZE, file_size - received_size)
                data = conn.recv(chunk_size)
                
                if not data:
                    break
                
                f.write(data)
                received_size += len(data)
        
        # Decrypt if needed
        if encrypted and salt:
            password = input("Enter decryption password: ")
            try:
                encryption_manager.decrypt_file(temp_filepath, filepath, password, salt)
                os.remove(temp_filepath)
                print(f"✅ File decrypted: {filepath}")
                logger.log_transfer(filename, file_size, str(addr), "SUCCESS", "Decrypted")
            except Exception as e:
                logger.log_transfer(filename, file_size, str(addr), "FAILED", f"Decryption error: {str(e)}")
                return False
        else:
            logger.log_transfer(filename, file_size, str(addr), "SUCCESS", "Plain transfer")
        
        print(f"✅ File received: {filename} ({file_size / 1024:.2f} KB)")
        return True
    
    except Exception as e:
        logger.log_error(f"File receive error: {str(e)}", str(addr))
        print(f"❌ Error receiving file: {str(e)}")
        return False


def handle_client(conn: socket.socket, addr: tuple):
    """
    Handle client connection
    
    Args:
        conn: Client socket connection
        addr: Client address
    """
    print(f"\n📡 New connection from {addr}")
    
    try:
        # Step 1: Authentication
        if not authenticate_client(conn, addr):
            conn.close()
            return
        
        # Step 2: Receive file count
        file_count_data = conn.recv(4)
        if len(file_count_data) < 4:
            conn.close()
            return
        
        file_count = struct.unpack('I', file_count_data)[0]  # I = unsigned int (4 bytes)
        print(f"📦 Expecting {file_count} file(s)...")
        
        # Step 3: Receive each file
        for i in range(file_count):
            print(f"\n📥 Receiving file {i + 1}/{file_count}...")
            if not receive_file(conn, addr, encrypted=ENABLE_ENCRYPTION):
                break
        
        print(f"✅ Session with {addr} completed!")
        
    except Exception as e:
        logger.log_error(f"Client handling error: {str(e)}", str(addr))
        print(f"❌ Error: {str(e)}")
    
    finally:
        conn.close()


def main():
    """Main server loop"""
    print("=" * 60)
    print("🔒 Secure File Transfer Server")
    print("=" * 60)
    
    # Setup
    setup_credentials()
    ensure_receive_dir()
    
    # Create server socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    
    print(f"\n✅ Server listening on {HOST}:{PORT}")
    print(f"📂 Receiving directory: {RECEIVE_DIR}")
    print(f"🔐 Encryption: {'ENABLED' if ENABLE_ENCRYPTION else 'DISABLED'}")
    print("\nWaiting for clients... (Press Ctrl+C to stop)\n")
    
    try:
        while True:
            try:
                conn, addr = server.accept()
                handle_client(conn, addr)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f"❌ Error accepting connection: {e}")
                continue
    
    except KeyboardInterrupt:
        print("\n\n🛑 Server shutting down...")
        summary = logger.get_transfer_summary()
        if summary:
            print(f"\n📊 Transfer Summary:")
            print(f"   Total Transfers: {summary['total_transfers']}")
            print(f"   Successful: {summary['successful']}")
            print(f"   Failed: {summary['failed']}")
            print(f"   Total Size: {summary['total_size_kb']:.2f} KB")
    
    finally:
        server.close()
        print("✅ Server closed.")


if __name__ == "__main__":
    main()
