"""
Authentication module for Secure File Transfer System
Handles password hashing and verification
"""

import hashlib
import secrets
import os


class PasswordManager:
    """Manages password hashing and verification"""
    
    @staticmethod
    def hash_password(password: str, salt: bytes = None) -> tuple:
        """
        Hash a password using PBKDF2
        
        Args:
            password: Plain text password
            salt: Optional salt (generated if not provided)
        
        Returns:
            tuple: (hashed_password, salt)
        """
        if salt is None:
            salt = secrets.token_bytes(32)
        
        hashed = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt,
            100000  # iterations
        )
        
        return hashed, salt
    
    @staticmethod
    def verify_password(password: str, hashed: bytes, salt: bytes) -> bool:
        """
        Verify a password against its hash
        
        Args:
            password: Plain text password to verify
            hashed: Stored hash
            salt: Stored salt
        
        Returns:
            bool: True if password matches, False otherwise
        """
        computed_hash, _ = PasswordManager.hash_password(password, salt)
        return computed_hash == hashed
    
    @staticmethod
    def create_credentials_file(password: str, filepath: str = "credentials.bin"):
        """
        Create a credentials file with hashed password
        
        Args:
            password: Plain text password
            filepath: Path to save credentials
        """
        hashed, salt = PasswordManager.hash_password(password)
        
        with open(filepath, 'wb') as f:
            f.write(salt)
            f.write(hashed)
        
        print(f"Credentials saved to {filepath}")
    
    @staticmethod
    def load_credentials(filepath: str = "credentials.bin") -> tuple:
        """
        Load credentials from file
        
        Args:
            filepath: Path to credentials file
        
        Returns:
            tuple: (hashed_password, salt)
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Credentials file not found: {filepath}")
        
        with open(filepath, 'rb') as f:
            salt = f.read(32)
            hashed = f.read()
        
        return hashed, salt
