from PySide6.QtCore import QObject, QThread, Signal, QTimer, QTime
from app.core.models import DownloadJob, DownloadStatus
from app.workers.download_worker import DownloadWorker
from app.core.config import Config
from app.core.database import Database
import os
from datetime import datetime

class DownloadManager(QObject):
    job_updated = Signal(int)  # job_id updated in DB/UI
    download_finished = Signal(str, str) # title, message for notification
    
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.active_workers = {}  # job_id -> (worker, thread)
        self.queue = []  # List of pending job_ids
        self.max_concurrent = Config.MAX_CONCURRENT_DOWNLOADS
        self.live_data = {} # job_id -> {"progress": 0, "speed": "0 KB/s"}
        self.paused_by_scheduler = set()

        # Scheduler Timer
        self.scheduler_timer = QTimer(self)
        self.scheduler_timer.timeout.connect(self.check_scheduler)
        self.scheduler_timer.start(30000) # Check every 30 seconds

    def check_scheduler(self):
        if not Config.SCHEDULE_ENABLED:
            # Nếu vừa tắt scheduler, hãy resume lại các job bị nó pause
            if self.paused_by_scheduler:
                for job_id in list(self.paused_by_scheduler):
                    self.resume_job(job_id)
                self.paused_by_scheduler.clear()
            return

        now = QTime.currentTime()
        start_time = QTime.fromString(Config.SCHEDULE_START, "HH:mm")
        end_time = QTime.fromString(Config.SCHEDULE_END, "HH:mm")

        is_in_window = False
        if start_time < end_time:
            is_in_window = start_time <= now <= end_time
        else: # Qua đêm (e.g. 22:00 to 06:00)
            is_in_window = now >= start_time or now <= end_time

        if not is_in_window:
            # Ngoài giờ -> Pause hết active workers
            for job_id in list(self.active_workers.keys()):
                self.pause_job(job_id)
                self.paused_by_scheduler.add(job_id)
        else:
            # Trong giờ -> Resume lại những cái bị pause bởi scheduler
            if self.paused_by_scheduler:
                for job_id in list(self.paused_by_scheduler):
                    self.resume_job(job_id)
                self.paused_by_scheduler.clear()

    def add_urls(self, urls, folder):
        from app.services.storage_service import StorageService
        
        new_jobs = []
        for url in urls:
            filename = StorageService.get_filename_from_url(url)
            category = self._get_category(filename)
            job = DownloadJob(
                url=url,
                filename=filename,
                folder=folder,
                category=category,
                status=DownloadStatus.PENDING
            )
            self.db.add_job(job)
            self.queue.append(job.id)
            new_jobs.append(job)
        
        self.process_queue()
        return new_jobs

    def _get_category(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        categories = {
            "Video": [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"],
            "Nhạc": [".mp3", ".wav", ".flac", ".aac", ".m4a"],
            "Tài liệu": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt"],
            "Nén": [".zip", ".rar", ".7z", ".tar", ".gz"],
            "Ứng dụng": [".exe", ".msi", ".apk", ".dmg"],
            "Ảnh": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg"]
        }
        for cat, exts in categories.items():
            if ext in exts:
                return cat
        return "Khác"

    def process_queue(self):
        while len(self.active_workers) < self.max_concurrent and self.queue:
            job_id = self.queue.pop(0)
            self.start_job(job_id)

    def start_job(self, job_id):
        # Load job from DB
        all_jobs = self.db.get_all_jobs()
        job = next((j for j in all_jobs if j.id == job_id), None)
        if not job:
            return

        # Only skip if file exists AND it was already marked as completed/skipped
        full_path = os.path.join(job.folder, job.filename)
        if os.path.exists(full_path) and job.status in [DownloadStatus.COMPLETED, DownloadStatus.SKIPPED]:
            job.status = DownloadStatus.SKIPPED
            job.progress = 100
            self.db.update_job(job)
            self.job_updated.emit(job_id)
            self.process_queue()
            return

        job.status = DownloadStatus.DOWNLOADING
        self.db.update_job(job)
        self.job_updated.emit(job_id)

        thread = QThread()
        worker = DownloadWorker(job)
        worker.moveToThread(thread)
        
        # Connect signals
        thread.started.connect(worker.run)
        worker.progress.connect(self.on_progress)
        worker.finished.connect(lambda jid, res: self.on_finished(jid, res))
        
        # Proper cleanup sequence
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        # Crucial: only remove from active_workers when the thread is actually finished
        thread.finished.connect(lambda: self.cleanup_thread(job_id))
        
        self.active_workers[job_id] = (worker, thread)
        thread.start()

    def cleanup_thread(self, job_id):
        if job_id in self.active_workers:
            del self.active_workers[job_id]
        self.process_queue()

    def on_progress(self, job_id, percent, speed):
        self.live_data[job_id] = {"progress": percent, "speed": speed}
        self.job_updated.emit(job_id)

    def on_finished(self, job_id, result):
        if job_id in self.live_data:
            del self.live_data[job_id]

        # Load job and update
        all_jobs = self.db.get_all_jobs()
        job = next((j for j in all_jobs if j.id == job_id), None)
        if job:
            if result == "completed":
                job.status = DownloadStatus.COMPLETED
                job.progress = 100
                self.db.update_job(job)
                self.download_finished.emit("Tải xong!", f"Đã tải xong file: {job.filename}")
            elif result == "cancelled":
                job.status = DownloadStatus.CANCELLED
                self.db.update_job(job)
            elif result == "paused":
                job.status = DownloadStatus.PAUSED
                self.db.update_job(job)
            else:
                if job.retry_count < Config.MAX_RETRIES:
                    job.retry_count += 1
                    job.status = DownloadStatus.PENDING
                    job.error_message = f"Thử lại {job.retry_count}: {result}"
                    self.db.update_job(job)
                    self.queue.append(job_id)
                else:
                    job.status = DownloadStatus.FAILED
                    job.error_message = result
                    self.db.update_job(job)
                    self.download_finished.emit("Lỗi tải xuống!", f"File {job.filename} gặp lỗi: {result}")
            
            self.job_updated.emit(job_id)

    def shutdown(self):
        """Safely stop all active threads."""
        threads = []
        for job_id in list(self.active_workers.keys()):
            worker, thread = self.active_workers[job_id]
            worker.cancel()
            thread.quit()
            threads.append(thread)
        
        # Wait for all threads to finish in parallel
        for thread in threads:
            if not thread.wait(3000): # Wait up to 3 seconds
                pass
        
        self.active_workers.clear()

    def pause_job(self, job_id):
        if job_id in self.active_workers:
            worker, thread = self.active_workers[job_id]
            worker.pause()
        elif job_id in self.queue:
            self.queue.remove(job_id)
            all_jobs = self.db.get_all_jobs()
            job = next((j for j in all_jobs if j.id == job_id), None)
            if job:
                job.status = DownloadStatus.PAUSED
                self.db.update_job(job)
                self.job_updated.emit(job_id)

    def resume_job(self, job_id):
        # Don't resume if already active
        if job_id in self.active_workers:
            return
            
        all_jobs = self.db.get_all_jobs()
        job = next((j for j in all_jobs if j.id == job_id), None)
        if job and job.status in [DownloadStatus.PAUSED, DownloadStatus.FAILED, DownloadStatus.CANCELLED]:
            job.status = DownloadStatus.PENDING
            self.db.update_job(job)
            self.queue.append(job_id)
            self.process_queue()
            self.job_updated.emit(job_id)

    def cancel_job(self, job_id):
        if job_id in self.active_workers:
            worker, thread = self.active_workers[job_id]
            worker.cancel()
        elif job_id in self.queue:
            self.queue.remove(job_id)
            all_jobs = self.db.get_all_jobs()
            job = next((j for j in all_jobs if j.id == job_id), None)
            if job:
                job.status = DownloadStatus.CANCELLED
                self.db.update_job(job)
                self.job_updated.emit(job_id)

    def delete_job(self, job_id, delete_file=False):
        # First stop the job if it's active
        if job_id in self.active_workers:
            worker, thread = self.active_workers[job_id]
            worker.cancel()
            # We should wait for it to finish or just let it finish then delete from DB
            # For simplicity, we'll mark it as deleted and then the cleanup will handle it?
            # Actually better to stop it first.
        
        if job_id in self.queue:
            self.queue.remove(job_id)

        all_jobs = self.db.get_all_jobs()
        job = next((j for j in all_jobs if j.id == job_id), None)
        
        if job:
            if delete_file and job.file_path and os.path.exists(job.file_path):
                try:
                    os.remove(job.file_path)
                except Exception as e:
                    print(f"Error deleting file: {e}")
            
            self.db.delete_job(job_id)
            self.job_updated.emit(job_id)
