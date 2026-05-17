from PySide6.QtCore import QObject, Signal, Slot
from app.core.models import DownloadJob, DownloadStatus
from app.downloaders.detector import detect_downloader
import time

class DownloadWorker(QObject):
    finished = Signal(int, str)  # job_id, final_status
    progress = Signal(int, int, str)  # job_id, percent, speed
    
    def __init__(self, job: DownloadJob):
        super().__init__()
        self.job = job
        self._is_cancelled = False
        self._is_paused = False
        self.downloader = None

    def cancel(self):
        self._is_cancelled = True
        if self.downloader:
            self.downloader.cancel()

    def pause(self):
        self._is_paused = True
        if self.downloader:
            self.downloader.cancel() # For aria2c, cancel will stop the process and we can resume later

    @Slot()
    def run(self):
        self.downloader = detect_downloader(self.job.url)
        
        def progress_cb(percent, speed):
            if not self._is_cancelled and not self._is_paused:
                self.progress.emit(self.job.id, percent, speed)

        def cancel_cb():
            return self._is_cancelled or self._is_paused

        result = self.downloader.download(self.job, progress_cb, cancel_cb)
        
        if self._is_paused:
            self.finished.emit(self.job.id, "paused")
        else:
            self.finished.emit(self.job.id, result)
