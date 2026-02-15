"""
Secure File Transfer Client
Sends encrypted files to authorized server with authentication
"""

import socket
import os
import sys
import struct
import getpass
from pathlib import Path
from crypto_utils import EncryptionManager

# Configuration
CHUNK_SIZE = 1024
ENABLE_ENCRYPTION = True

# Initialize encryption manager
encryption_manager = EncryptionManager()


def connect_to_server(host: str, port: int) -> socket.socket:
    """
    Connect to the server
    
    Args:
        host: Server IP address
        port: Server port
    
    Returns:
        socket.socket: Connected socket
    """
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((host, port))
        print(f"✅ Connected to server at {host}:{port}")
        return client
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        sys.exit(1)


def authenticate(client: socket.socket) -> bool:
    """
    Authenticate with the server
    
    Args:
        client: Connected socket
    
    Returns:
        bool: True if authentication successful
    """
    try:
        password = getpass.getpass("Enter password: ")
        client.send(password.encode())
        
        response = client.recv(1024).decode()
        
        if response == "AUTH_SUCCESS":
            print("✅ Authentication successful!")
            return True
        else:
            print("❌ Authentication failed!")
            return False
    
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return False


def get_files_to_transfer() -> list:
    """
    Get list of files to transfer from user
    
    Returns:
        list: List of file paths
    """
    files = []
    
    while True:
        file_path = input("\nEnter file path (or 'done' to finish): ").strip()
        
        if file_path.lower() == 'done':
            break
        
        if not os.path.exists(file_path):
            print("❌ File not found!")
            continue
        
        if not os.path.isfile(file_path):
            print("❌ Path is not a file!")
            continue
        
        files.append(file_path)
        print(f"✅ Added: {file_path}")
    
    return files


def send_file(client: socket.socket, file_path: str, use_encryption: bool = False) -> bool:
    """
    Send a file to the server
    
    Args:
        client: Connected socket
        file_path: Path to file to send
        use_encryption: Whether to encrypt the file
    
    Returns:
        bool: True if file sent successfully
    """
    try:
        # Check if file exists
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return False
        
        file_size = os.path.getsize(file_path)
        filename = os.path.basename(file_path)
        
        print(f"\n📤 Sending: {filename} ({file_size / 1024:.2f} KB)")
        
        # For encrypted transfer
        salt = None
        if use_encryption:
            # Encrypt the file
            encrypted_path = file_path + ".encrypted"
            password = getpass.getpass("Enter encryption password: ")
            
            print("🔐 Encrypting file...")
            salt = encryption_manager.encrypt_file(file_path, encrypted_path, password)
            
            # Update file info
            file_path = encrypted_path
            file_size = os.path.getsize(file_path)
            filename = filename + ".encrypted"
            print(f"✅ File encrypted. New size: {file_size / 1024:.2f} KB")
        
        # Send filename
        client.send(filename.encode())
        
        # Send file size (8 bytes - unsigned long long)
        client.send(struct.pack('Q', file_size))
        
        # Send salt if encrypted
        if salt:
            client.send(salt)
        
        # Send file data
        sent_size = 0
        with open(file_path, 'rb') as f:
            while True:
                data = f.read(CHUNK_SIZE)
                if not data:
                    break
                client.send(data)
                sent_size += len(data)
                
                # Progress indicator
                progress = (sent_size / file_size) * 100
                print(f"   Progress: {progress:.1f}% ({sent_size}/{file_size} bytes)", end='\r')
        
        print(f"\n✅ File sent successfully! ({file_size / 1024:.2f} KB)")
        
        # Cleanup encrypted file if it was created
        if use_encryption and os.path.exists(file_path):
            os.remove(file_path)
        
        return True
    
    except Exception as e:
        print(f"❌ Error sending file: {e}")
        return False


def main():
    """Main client function"""
    print("=" * 60)
    print("🔒 Secure File Transfer Client")
    print("=" * 60)
    
    # Get server details
    print("\n📋 Server Configuration:")
    host = input("Server IP (default 127.0.0.1): ").strip() or "127.0.0.1"
    port_input = input("Server Port (default 5000): ").strip()
    port = int(port_input) if port_input else 5000
    
    # Connect to server
    print(f"\n🔗 Connecting to {host}:{port}...")
    client = connect_to_server(host, port)
    
    # Authenticate
    print("\n🔐 Authentication:")
    if not authenticate(client):
        client.close()
        sys.exit(1)
    
    # Get files to transfer
    print("\n📁 File Selection:")
    files = get_files_to_transfer()
    
    if not files:
        print("❌ No files selected!")
        client.close()
        sys.exit(1)
    
    # Send file count (4 bytes - unsigned int)
    file_count = len(files)
    client.send(struct.pack('I', file_count))
    print(f"\n📦 Sending {file_count} file(s)...")
    
    # Send each file
    successful = 0
    for i, file_path in enumerate(files, 1):
        print(f"\n[{i}/{file_count}]")
        if send_file(client, file_path, use_encryption=ENABLE_ENCRYPTION):
            successful += 1
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Transfer Summary:")
    print(f"   Total Files: {file_count}")
    print(f"   Successful: {successful}")
    print(f"   Failed: {file_count - successful}")
    print("=" * 60)
    
    client.close()
    print("✅ Client closed.")


if __name__ == "__main__":
    main()
