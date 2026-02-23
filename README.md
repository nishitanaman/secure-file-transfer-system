# 🔒 Secure File Transfer System

A professional-grade Python-based client-server application for securely transferring files over TCP sockets with authentication, encryption, and comprehensive logging.

---

## 🎯 Project Overview

This system demonstrates how companies like DRDO, banks, and corporate networks securely transfer sensitive files across networks.

### Real-World Use Cases
- **Defense & Military**: Secure document transfers between governmental networks
- **Banking & Finance**: Sensitive transaction data and reports
- **Corporate Networks**: Internal file sharing with encryption

---

## ✨ Features

### 1️⃣ **Network File Transfer**
- TCP/IP socket-based communication (Port 5000)
- Chunked file transfer (1024 bytes per chunk)
- Works with files of any size
- Progress tracking and real-time feedback

### 2️⃣ **Password Authentication**
- PBKDF2 password hashing with SHA-256
- Prevents unauthorized access
- 100,000 iterations for maximum security
- 32-byte cryptographic salt

### 3️⃣ **File Encryption (AES)**
- Fernet symmetric encryption (AES-based)
- Client-side encryption before transmission
- Protects files even if intercepted
- Password-based key derivation

### 4️⃣ **Multiple File Support**
- Send multiple files in a single session
- Sequential file transfer
- Per-file tracking and logging

### 5️⃣ **Comprehensive Logging**
- CSV-based transfer log with timestamps
- Authentication event tracking
- Error logging and debugging

### 6️⃣ **Modular & Production-Ready Code**
- Clean separation of concerns
- Reusable utility modules
- Type hints for better code quality
- Professional logging system


### 7️⃣ **Web Dashboard (New)**
- Browser-based login using existing server credentials
- Multi-file upload from desktop browser
- Session-based login and upload workflow
- Live transfer stats + recent file table

---

## 🏗️ Project Structure

```
secure-file-transfer-system/
├── server.py              # Main server application
├── client.py              # Main client application
├── web_app.py             # Browser dashboard + uploads
├── auth.py                # Authentication module
├── crypto_utils.py        # Encryption/decryption utilities
├── logger_utils.py        # Logging and transfer tracking
├── static/styles.css      # Web UI styling
├── received_files/        # Server saves files here
├── transfer_log.csv       # Transfer history (auto-created)
├── server_credentials.bin # Password hash (auto-created)
└── README.md              # This file
```

---

## 🔧 Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Install Dependencies
```bash
pip install cryptography
```

---

## 🚀 How to Run

### Step 1: Start the Server
```bash
python3 server.py
```

### Step 2: Run the Client
```bash
python3 client.py
```

### Step 3: Run the Web Dashboard (Optional)
```bash
python3 web_app.py
```
Open: `http://127.0.0.1:8000`

---


### Quick Local Website-Style Test (2 Terminals)
Use this exact flow if you just want to verify everything quickly:

**Terminal 1 (Server):**
```bash
python3 server.py
```
- When asked for password on first run, set: `test123`
- Server runs on port `5000`
- Keep this terminal open

**Terminal 2 (Client):**
```bash
python3 client.py
```
- Server IP: use the IP shown by your environment (or `127.0.0.1` for same machine)
- Server Port: `5000`
- Password: `test123`
- File to send: `test.txt`
- Then type `done`

If authentication and password match, file transfer will complete successfully.

---

## 📋 Quick Start Example

**Terminal 1 - Server:**
```bash
$ python3 server.py
============================================================
🔒 Secure File Transfer Server
============================================================

⚠️  No credentials found. Creating new credentials...
Enter server password: mysecurepass
✅ Credentials created successfully!

✅ Server listening on 0.0.0.0:5000
🔐 Encryption: ENABLED

Waiting for clients... (Press Ctrl+C to stop)
```

**Terminal 2 - Client:**
```bash
$ python3 client.py
============================================================
🔒 Secure File Transfer Client
============================================================

Server IP (default 127.0.0.1): 127.0.0.1
Server Port (default 5000): 5000
Enter password: mysecurepass
✅ Authentication successful!

Enter file path (or 'done' to finish): test.txt
✅ Added: test.txt
Enter file path (or 'done' to finish): done

📦 Sending 1 file(s)...
✅ File sent successfully!
```

---

## 📊 Logging

### Transfer Log (`transfer_log.csv`)
```
Timestamp,Event,Filename,Size (KB),Client IP,Status,Details
2026-02-15 14:30:45,FILE_TRANSFER,test.txt,0.15,127.0.0.1,SUCCESS,Decrypted
2026-02-15 14:29:30,AUTHENTICATION,-,-,127.0.0.1,AUTH_SUCCESS,Password verified
```

---

## 🔐 Security Features

### Password Authentication
- PBKDF2-SHA256 hashing
- 100,000 iterations
- 32-byte random salt
- Passwords never stored in plain text

### File Encryption
- Fernet (AES-based) symmetric encryption
- Client-side encryption before transmission
- Password-based key derivation
- Automatic cleanup of temporary files

---

## 💡 Code Architecture

### Modules

**auth.py** - Authentication Module
- `PasswordManager.hash_password()` - Hash with salt
- `PasswordManager.verify_password()` - Verify password
- `PasswordManager.create_credentials_file()` - Save credentials
- `PasswordManager.load_credentials()` - Load credentials

**crypto_utils.py** - Encryption Module
- `EncryptionManager.generate_key()` - Derive key from password
- `EncryptionManager.encrypt_file()` - Encrypt file to disk
- `EncryptionManager.decrypt_file()` - Decrypt file from disk

**logger_utils.py** - Logging Module
- `TransferLogger.log_transfer()` - Log file transfer
- `TransferLogger.log_authentication()` - Log auth events
- `TransferLogger.log_error()` - Log errors

**web_app.py** - Web Frontend
- `/login` route authenticates using `server_credentials.bin`
- `/dashboard` route supports multi-file upload
- Session/cookie authentication with secure upload handling
- Reuses `TransferLogger` for consistent audit trails

---

## 🧪 Testing

### Test Case 1: Basic Transfer
```bash
# Terminal 1
python3 server.py

# Terminal 2
python3 client.py
# Enter: test.txt
```

### Test Case 2: Wrong Password
```bash
# Server rejects with AUTH_FAILED
```

### Test Case 3: Different Machines
```bash
# Server (Machine A)
python3 server.py

# Client (Machine B)
python3 client.py
# Server IP: <Machine A IP>
```

---

## 🛡️ Security Notes

✅ **Secure:**
- Passwords hashed with PBKDF2
- Files encrypted before transmission
- Cryptographic salt prevents rainbow tables
- Authentication required

⚠️ **Educational (Not Production):**
- Single shared password
- No TLS/SSL for sockets
- Plain text password input
- No rate limiting

### Production Recommendations
1. Use TLS/SSL for encrypted sockets
2. Implement per-user authentication (OAuth2)
3. Add rate limiting
4. Use external credential management
5. Add file integrity checksums
6. Implement access control lists

---

## 📚 Learning Outcomes

- Network programming (TCP/IP sockets)
- Cryptography (PBKDF2, Fernet/AES)
- Authentication and authorization
- File I/O and binary protocols
- Modular Python architecture
- Professional code documentation

---

## 🚀 Future Phases

**Phase 2:**
- Concurrent client handling
- File compression
- Resume transfers

**Phase 3:**
- Web dashboard
- User management
- Database logging

**Phase 4:**
- Distributed storage
- Load balancing
- Cloud integration

---

## 📝 License

Educational use | Free to modify

---

**Happy Secure Transferring! 🔐✨**
