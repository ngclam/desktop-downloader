from app.core.models import DownloadJob

class BaseDownloader:
    def download(self, job: DownloadJob, progress_callback, cancel_callback):
        raise NotImplementedError

    def cancel(self):
        """Cancel the ongoing download."""
        pass
