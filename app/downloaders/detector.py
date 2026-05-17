from app.downloaders.aria2_downloader import Aria2Downloader
from app.downloaders.gdrive_downloader import GDriveDownloader

def detect_downloader(url: str):
    if "drive.google.com" in url or "docs.google.com" in url:
        return GDriveDownloader()
    
    # Magnet links và torrent files luôn dùng Aria2
    if url.startswith("magnet:") or url.lower().endswith(".torrent") or "torrent" in url.lower():
        return Aria2Downloader()
        
    return Aria2Downloader()
