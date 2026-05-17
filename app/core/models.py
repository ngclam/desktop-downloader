from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

class DownloadStatus(Enum):
    PENDING = "Đang chờ"
    DOWNLOADING = "Đang tải"
    PAUSED = "Tạm dừng"
    COMPLETED = "Hoàn thành"
    FAILED = "Lỗi"
    CANCELLED = "Đã hủy"
    DELETED = "Đã xóa"
    SKIPPED = "Bỏ qua"

@dataclass
class DownloadJob:
    id: Optional[int] = None
    url: str = ""
    filename: str = ""
    folder: str = ""
    file_path: str = ""
    category: str = "Khác"
    checksum: str = "" # Hỗ trợ md5=..., sha-1=...
    status: DownloadStatus = DownloadStatus.PENDING
    progress: int = 0
    error_message: str = ""
    retry_count: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    speed: str = "0 KB/s"
