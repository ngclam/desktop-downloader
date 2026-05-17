import os

class Config:
    APP_NAME = "Desktop Downloader"
    VERSION = "0.1.0"
    
    # Storage
    STORAGE_DIR = os.path.join(os.getcwd(), "storage")
    DATABASE_NAME = "downloads.db"
    DATABASE_PATH = os.path.join(STORAGE_DIR, DATABASE_NAME)
    
    # Defaults
    DEFAULT_DOWNLOAD_FOLDER = os.path.expanduser("~/Downloads")
    MAX_CONCURRENT_DOWNLOADS = 3
    MAX_RETRIES = 3
    
    # Speed Optimization
    ARIA2_SPLIT = 16
    ARIA2_MAX_CONNECTIONS = 16
    
    # Advanced Features
    SPEED_LIMIT = "0"  # 0 = unlimited, e.g., "500K", "1M"
    SCHEDULE_ENABLED = False
    SCHEDULE_START = "00:00"
    SCHEDULE_END = "06:00"
    
    # Proxy Settings
    PROXY_ENABLED = False
    PROXY_TYPE = "HTTP" # HTTP or SOCKS5
    PROXY_HOST = ""
    PROXY_PORT = ""
    PROXY_USER = ""
    PROXY_PASS = ""
    PROXY_LIST = [] # Danh sách proxy: [{"host":..., "port":..., "user":..., "pass":...}]
    
    # Global Authentication (HTTP/FTP)
    AUTH_USER = ""
    AUTH_PASS = ""
    
    # Categories
    CATEGORIES = {
        "Video": [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"],
        "Nhạc": [".mp3", ".wav", ".flac", ".aac", ".m4a"],
        "Tài liệu": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt"],
        "Nén": [".zip", ".rar", ".7z", ".tar", ".gz"],
        "Ứng dụng": [".exe", ".msi", ".apk", ".dmg"],
        "Ảnh": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg"]
    }

if not os.path.exists(Config.STORAGE_DIR):
    os.makedirs(Config.STORAGE_DIR)
