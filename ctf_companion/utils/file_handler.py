"""
File Upload and Processing Handler
Supports images, binaries, PCAPs, text files, etc.
"""

import os
import base64
import mimetypes
from pathlib import Path
from typing import Dict, Optional, Tuple


class FileHandler:
    """Handle file uploads and processing for CTF challenges"""
    
    # Supported file categories
    SUPPORTED_TYPES = {
        "image": [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"],
        "binary": [".exe", ".elf", ".dll", ".so"],
        "archive": [".zip", ".tar", ".gz", ".bz2", ".7z", ".rar"],
        "pcap": [".pcap", ".pcapng", ".cap"],
        "text": [".txt", ".log", ".md", ".json", ".xml", ".html"],
        "document": [".pdf", ".doc", ".docx"],
        "other": []
    }
    
    # Max file size (50MB)
    MAX_FILE_SIZE = 50 * 1024 * 1024
    
    @staticmethod
    def validate_file(file_path: str) -> Tuple[bool, str]:
        """Validate if file exists and is readable"""
        path = Path(file_path)
        
        if not path.exists():
            return (False, f"File not found: {file_path}")
        
        if not path.is_file():
            return (False, f"Not a file: {file_path}")
        
        if not os.access(path, os.R_OK):
            return (False, f"File not readable: {file_path}")
        
        # Check file size
        size = path.stat().st_size
        if size > FileHandler.MAX_FILE_SIZE:
            return (False, f"File too large: {size / 1024 / 1024:.2f}MB (max: 50MB)")
        
        return (True, "Valid")
    
    @staticmethod
    def get_file_category(file_path: str) -> str:
        """Get file category based on extension"""
        ext = Path(file_path).suffix.lower()
        
        for category, extensions in FileHandler.SUPPORTED_TYPES.items():
            if ext in extensions:
                return category
        
        return "other"
    
    @staticmethod
    def get_file_info(file_path: str) -> Dict:
        """Get detailed file information"""
        path = Path(file_path)
        
        if not path.exists():
            return {"error": "File not found"}
        
        stat = path.stat()
        mime_type, _ = mimetypes.guess_type(file_path)
        
        return {
            "name": path.name,
            "path": str(path.absolute()),
            "size": stat.st_size,
            "size_human": FileHandler.format_size(stat.st_size),
            "extension": path.suffix,
            "mime_type": mime_type or "unknown",
            "category": FileHandler.get_file_category(file_path),
            "is_binary": FileHandler.is_binary(file_path)
        }
    
    @staticmethod
    def format_size(size: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"
    
    @staticmethod
    def is_binary(file_path: str) -> bool:
        """Check if file is binary"""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(8192)
                # Check for null bytes (common in binary files)
                return b'\x00' in chunk
        except:
            return True
    
    @staticmethod
    def read_file(file_path: str, max_size: int = 10000) -> Tuple[bool, str]:
        """Read file content (text files only)"""
        if FileHandler.is_binary(file_path):
            return (False, "Binary file - cannot display as text")
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(max_size)
                if len(content) == max_size:
                    content += "\n... [truncated]"
                return (True, content)
        except Exception as e:
            return (False, f"Error reading file: {str(e)}")
    
    @staticmethod
    def encode_file_base64(file_path: str) -> Optional[str]:
        """Encode file as base64 (for binary files)"""
        try:
            with open(file_path, 'rb') as f:
                return base64.b64encode(f.read()).decode('utf-8')
        except Exception as e:
            return None
    
    @staticmethod
    def analyze_file_with_tools(file_path: str) -> Dict[str, str]:
        """Suggest tools based on file type"""
        category = FileHandler.get_file_category(file_path)
        file_info = FileHandler.get_file_info(file_path)
        
        suggestions = {
            "image": [
                "exiftool - Check metadata",
                "steghide - Extract hidden data",
                "zsteg - Detect LSB steganography",
                "binwalk - Find embedded files",
                "strings - Extract readable strings"
            ],
            "binary": [
                "file - Identify file type",
                "strings - Extract readable strings",
                "ltrace - Trace library calls",
                "strace - Trace system calls",
                "radare2 - Reverse engineer",
                "gdb - Debug the binary"
            ],
            "archive": [
                "file - Identify archive type",
                "binwalk - Extract contents",
                "7z x - Extract archive",
                "tar -xvf - Extract tar archive",
                "unzip - Extract zip archive"
            ],
            "pcap": [
                "wireshark - Analyze packets (GUI)",
                "tcpdump - Read pcap file",
                "tshark - Command-line analysis",
                "strings - Extract readable data"
            ],
            "text": [
                "cat - Display contents",
                "grep - Search for patterns",
                "strings - Extract strings",
                "base64 -d - Decode base64"
            ],
            "document": [
                "exiftool - Check metadata",
                "pdfinfo - PDF information",
                "strings - Extract text",
                "binwalk - Check for embedded files"
            ]
        }
        
        return {
            "category": category,
            "info": file_info,
            "suggested_tools": suggestions.get(category, [
                "file - Identify file type",
                "strings - Extract strings",
                "hexdump - View hex dump"
            ])
        }
    
    @staticmethod
    def create_file_summary(file_path: str) -> str:
        """Create a summary string for AI context"""
        info = FileHandler.get_file_info(file_path)
        analysis = FileHandler.analyze_file_with_tools(file_path)
        
        summary = f"""File uploaded: {info['name']}
Path: {info['path']}
Size: {info['size_human']}
Type: {info['mime_type']}
Category: {info['category']}

Suggested analysis tools:
"""
        for tool in analysis['suggested_tools']:
            summary += f"  - {tool}\n"
        
        # Add file preview for text files
        if not info['is_binary']:
            success, content = FileHandler.read_file(file_path, max_size=500)
            if success:
                summary += f"\nFile preview:\n{content[:500]}\n"
        
        return summary