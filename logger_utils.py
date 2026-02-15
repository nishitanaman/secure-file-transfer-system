"""
Logging utilities for Secure File Transfer System
Tracks file transfers and system events
"""

import logging
import csv
import os
from datetime import datetime


class TransferLogger:
    """Handles logging of file transfers and system events"""
    
    def __init__(self, log_file: str = "transfer_log.csv"):
        """
        Initialize the transfer logger
        
        Args:
            log_file: Path to CSV log file
        """
        self.log_file = log_file
        self.setup_logging()
        self.ensure_csv_headers()
    
    def setup_logging(self):
        """Setup Python logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('transfer_system.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def ensure_csv_headers(self):
        """Ensure CSV file has headers"""
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'Timestamp',
                    'Event',
                    'Filename',
                    'Size (KB)',
                    'Client IP',
                    'Status',
                    'Details'
                ])
    
    def log_transfer(self, filename: str, size_bytes: int, client_ip: str, 
                     status: str = "SUCCESS", details: str = ""):
        """
        Log a file transfer event
        
        Args:
            filename: Name of transferred file
            size_bytes: Size of file in bytes
            client_ip: Client IP address
            status: Transfer status (SUCCESS/FAILED/RECEIVED)
            details: Additional details
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        size_kb = size_bytes / 1024
        
        with open(self.log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                'FILE_TRANSFER',
                filename,
                f"{size_kb:.2f}",
                client_ip,
                status,
                details
            ])
        
        self.logger.info(
            f"Transfer: {filename} ({size_kb:.2f} KB) from {client_ip} - {status} {details}"
        )
    
    def log_authentication(self, client_ip: str, status: str, details: str = ""):
        """
        Log authentication event
        
        Args:
            client_ip: Client IP address
            status: AUTH_SUCCESS or AUTH_FAILED
            details: Additional details
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        with open(self.log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                'AUTHENTICATION',
                '-',
                '-',
                client_ip,
                status,
                details
            ])
        
        self.logger.info(f"Authentication from {client_ip} - {status} {details}")
    
    def log_error(self, error_msg: str, client_ip: str = "unknown"):
        """
        Log an error event
        
        Args:
            error_msg: Error message
            client_ip: Client IP address
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        with open(self.log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                'ERROR',
                '-',
                '-',
                client_ip,
                'FAILED',
                error_msg
            ])
        
        self.logger.error(f"Error from {client_ip}: {error_msg}")
    
    def get_transfer_summary(self) -> dict:
        """
        Get summary of all transfers
        
        Returns:
            dict: Summary statistics
        """
        total_transfers = 0
        total_size = 0
        successful_transfers = 0
        failed_transfers = 0
        
        if not os.path.exists(self.log_file):
            return {}
        
        with open(self.log_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['Event'] == 'FILE_TRANSFER':
                    total_transfers += 1
                    if row['Size (KB)'] != '-':
                        try:
                            total_size += float(row['Size (KB)'])
                        except ValueError:
                            pass
                    
                    if row['Status'] == 'SUCCESS':
                        successful_transfers += 1
                    elif row['Status'] == 'FAILED':
                        failed_transfers += 1
        
        return {
            'total_transfers': total_transfers,
            'successful': successful_transfers,
            'failed': failed_transfers,
            'total_size_kb': total_size
        }
