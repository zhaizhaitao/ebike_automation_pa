"""
Utility functions for eBike automation
"""

import os
import sys
from datetime import datetime
from typing import Optional


def ensure_dir(directory: str) -> None:
    """Create directory if it doesn't exist"""
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"📁 Created directory: {directory}")


def save_file(file_path: str, content: str, encoding: str = 'utf-8') -> None:
    """Save content to file"""
    ensure_dir(os.path.dirname(file_path))
    
    with open(file_path, 'w', encoding=encoding) as f:
        f.write(content)
    
    print(f"💾 Saved file: {os.path.basename(file_path)}")


def read_file(file_path: str, encoding: str = 'utf-8') -> str:
    """Read file content"""
    with open(file_path, 'r', encoding=encoding) as f:
        return f.read()


def simplify_protocol_name(protocol_full: str) -> str:
    """
    Simplify protocol name for folder naming
    
    Examples:
        CAN-溧水协议 -> 溧水协议
        UART-5S -> 5S
    """
    if '-' in protocol_full:
        return protocol_full.split('-', 1)[1]
    return protocol_full


def format_timestamp(format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """Get formatted current timestamp"""
    return datetime.now().strftime(format_str)


def get_platform_type() -> str:
    """Get current platform (Windows/Linux/Mac)"""
    if sys.platform.startswith('win'):
        return 'Windows'
    elif sys.platform.startswith('linux'):
        return 'Linux'
    elif sys.platform.startswith('darwin'):
        return 'Mac'
    return 'Unknown'


def normalize_path(path: str) -> str:
    """Normalize file path for current platform"""
    return os.path.normpath(path)


def confirm_action(message: str, default: bool = True) -> bool:
    """
    Ask user for confirmation
    
    Args:
        message: Confirmation message
        default: Default choice if user just presses Enter
    
    Returns:
        True if user confirms, False otherwise
    """
    prompt = f"{message} ({'Y/n' if default else 'y/N'}): "
    
    response = input(prompt).strip().lower()
    
    if not response:
        return default
    
    return response in ['y', 'yes', 'Y', 'YES', '是', 'y']


if __name__ == '__main__':
    # Test utilities
    print(f"Platform: {get_platform_type()}")
    print(f"Timestamp: {format_timestamp()}")
    print(f"Protocol simplification: {simplify_protocol_name('CAN-溧水协议')}")
