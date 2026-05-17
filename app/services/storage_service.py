import os
import re

class StorageService:
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        # Remove invalid characters for filenames
        filename = re.sub(r'[\\/*?:"<>|]', "", filename)
        # Prevent very long filenames
        return filename[:255]

    @staticmethod
    def get_safe_path(folder: str, filename: str) -> str:
        sanitized = StorageService.sanitize_filename(filename)
        # Ensure the path is within the intended folder
        abs_folder = os.path.abspath(folder)
        target_path = os.path.abspath(os.path.join(abs_folder, sanitized))
        
        if not target_path.startswith(abs_folder):
            raise ValueError("Path traversal detected")
            
        return target_path

    @staticmethod
    def get_filename_from_url(url: str) -> str:
        # Basic filename extraction from URL
        path = url.split('?')[0]
        filename = os.path.basename(path)
        if not filename:
            filename = "download"
        return filename
