"""
Encryption utilities for Secure File Transfer System
Handles AES encryption and decryption
"""

import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64


class EncryptionManager:
    """Manages file encryption and decryption using AES (Fernet)"""
    
    @staticmethod
    def generate_key(password: str, salt: bytes = None) -> tuple:
        """
        Generate encryption key from password
        
        Args:
            password: Password to derive key from
            salt: Optional salt for key derivation
        
        Returns:
            tuple: (encryption_key, salt)
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key, salt
    
    @staticmethod
    def encrypt_file(input_file: str, output_file: str, password: str) -> bytes:
        """
        Encrypt a file with AES
        
        Args:
            input_file: Path to file to encrypt
            output_file: Path to save encrypted file
            password: Password for encryption
        
        Returns:
            bytes: Salt used for key derivation
        """
        key, salt = EncryptionManager.generate_key(password)
        cipher = Fernet(key)
        
        # Read the file
        with open(input_file, 'rb') as f:
            plaintext = f.read()
        
        # Encrypt
        encrypted_data = cipher.encrypt(plaintext)
        
        # Write encrypted data
        with open(output_file, 'wb') as f:
            f.write(encrypted_data)
        
        return salt
    
    @staticmethod
    def decrypt_file(input_file: str, output_file: str, password: str, salt: bytes) -> None:
        """
        Decrypt a file with AES
        
        Args:
            input_file: Path to encrypted file
            output_file: Path to save decrypted file
            password: Password for decryption
            salt: Salt used during encryption
        """
        key, _ = EncryptionManager.generate_key(password, salt)
        cipher = Fernet(key)
        
        # Read encrypted file
        with open(input_file, 'rb') as f:
            encrypted_data = f.read()
        
        # Decrypt
        plaintext = cipher.decrypt(encrypted_data)
        
        # Write decrypted data
        with open(output_file, 'wb') as f:
            f.write(plaintext)
    
    @staticmethod
    def encrypt_bytes(data: bytes, password: str) -> tuple:
        """
        Encrypt bytes in memory
        
        Args:
            data: Data to encrypt
            password: Password for encryption
        
        Returns:
            tuple: (encrypted_data, salt)
        """
        key, salt = EncryptionManager.generate_key(password)
        cipher = Fernet(key)
        encrypted_data = cipher.encrypt(data)
        return encrypted_data, salt
    
    @staticmethod
    def decrypt_bytes(encrypted_data: bytes, password: str, salt: bytes) -> bytes:
        """
        Decrypt bytes in memory
        
        Args:
            encrypted_data: Encrypted data
            password: Password for decryption
            salt: Salt used during encryption
        
        Returns:
            bytes: Decrypted data
        """
        key, _ = EncryptionManager.generate_key(password, salt)
        cipher = Fernet(key)
        plaintext = cipher.decrypt(encrypted_data)
        return plaintext
