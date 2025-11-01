"""
Encryption Utility for Secure Data Transmission
Provides AES encryption/decryption for sensitive data
"""

import os
import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from typing import Union, Optional

from utils.logger import get_logger

logger = get_logger(__name__)


class EncryptionManager:
    """Handles encryption and decryption of sensitive data"""
    
    def __init__(self, key: Optional[bytes] = None, password: Optional[str] = None):
        """
        Initialize encryption manager
        
        Args:
            key: Encryption key (32 bytes). If not provided, will be generated.
            password: Password to derive key from. Used if key is not provided.
        """
        if key:
            self.key = key
        elif password:
            self.key = self._derive_key_from_password(password)
        else:
            self.key = Fernet.generate_key()
        
        self.cipher = Fernet(self.key)
        logger.debug("Encryption manager initialized")
    
    @staticmethod
    def _derive_key_from_password(password: str, salt: Optional[bytes] = None) -> bytes:
        """
        Derive encryption key from password using PBKDF2
        
        Args:
            password: User password
            salt: Salt for key derivation. If None, will use fixed salt (not recommended for production)
        
        Returns:
            Derived encryption key
        """
        if salt is None:
            # Use a fixed salt (for demo purposes only)
            # In production, store salt securely and use unique salt per user/session
            salt = b'surveillance_system_salt_2025'
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def encrypt(self, data: Union[str, bytes]) -> bytes:
        """
        Encrypt data
        
        Args:
            data: Data to encrypt (string or bytes)
        
        Returns:
            Encrypted data
        """
        try:
            if isinstance(data, str):
                data = data.encode()
            
            encrypted = self.cipher.encrypt(data)
            logger.debug(f"Data encrypted: {len(data)} bytes -> {len(encrypted)} bytes")
            return encrypted
            
        except Exception as e:
            logger.error("Encryption failed", exception=e)
            raise
    
    def decrypt(self, encrypted_data: bytes) -> bytes:
        """
        Decrypt data
        
        Args:
            encrypted_data: Encrypted data
        
        Returns:
            Decrypted data
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_data)
            logger.debug(f"Data decrypted: {len(encrypted_data)} bytes -> {len(decrypted)} bytes")
            return decrypted
            
        except Exception as e:
            logger.error("Decryption failed", exception=e)
            raise
    
    def encrypt_file(self, input_path: str, output_path: str):
        """
        Encrypt a file
        
        Args:
            input_path: Path to input file
            output_path: Path to save encrypted file
        """
        try:
            with open(input_path, 'rb') as f:
                data = f.read()
            
            encrypted = self.encrypt(data)
            
            with open(output_path, 'wb') as f:
                f.write(encrypted)
            
            logger.info(f"File encrypted: {input_path} -> {output_path}")
            
        except Exception as e:
            logger.error("File encryption failed", exception=e)
            raise
    
    def decrypt_file(self, input_path: str, output_path: str):
        """
        Decrypt a file
        
        Args:
            input_path: Path to encrypted file
            output_path: Path to save decrypted file
        """
        try:
            with open(input_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted = self.decrypt(encrypted_data)
            
            with open(output_path, 'wb') as f:
                f.write(decrypted)
            
            logger.info(f"File decrypted: {input_path} -> {output_path}")
            
        except Exception as e:
            logger.error("File decryption failed", exception=e)
            raise
    
    def get_key_string(self) -> str:
        """Get encryption key as base64 string"""
        return self.key.decode()
    
    @staticmethod
    def generate_key() -> bytes:
        """Generate a new encryption key"""
        return Fernet.generate_key()


def hash_password(password: str, salt: Optional[str] = None) -> str:
    """
    Hash password using SHA-256
    
    Args:
        password: Password to hash
        salt: Optional salt
    
    Returns:
        Hashed password
    """
    if salt:
        password = password + salt
    
    hashed = hashlib.sha256(password.encode()).hexdigest()
    return hashed


def verify_password(password: str, hashed_password: str, salt: Optional[str] = None) -> bool:
    """
    Verify password against hash
    
    Args:
        password: Password to verify
        hashed_password: Stored hash
        salt: Optional salt
    
    Returns:
        True if password matches
    """
    return hash_password(password, salt) == hashed_password


def generate_token(length: int = 32) -> str:
    """
    Generate random token
    
    Args:
        length: Token length in bytes
    
    Returns:
        Random token as hex string
    """
    return os.urandom(length).hex()


# Example usage
if __name__ == "__main__":
    # Initialize with password
    encryptor = EncryptionManager(password="my_secure_password")
    
    # Encrypt text
    plaintext = "This is sensitive surveillance data"
    encrypted = encryptor.encrypt(plaintext)
    print(f"Encrypted: {encrypted}")
    
    # Decrypt
    decrypted = encryptor.decrypt(encrypted).decode()
    print(f"Decrypted: {decrypted}")
    
    # Verify
    assert plaintext == decrypted
    print("✓ Encryption/Decryption successful")
    
    # Password hashing
    password = "admin123"
    hashed = hash_password(password)
    print(f"\nPassword hash: {hashed}")
    print(f"Password valid: {verify_password(password, hashed)}")
    
    # Generate token
    token = generate_token()
    print(f"\nGenerated token: {token}")
