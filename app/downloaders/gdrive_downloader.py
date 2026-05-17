import subprocess
import os
import re
from app.downloaders.base import BaseDownloader
from app.core.models import DownloadJob

class GDriveDownloader(BaseDownloader):
    def __init__(self):
        self.process = None
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True
        if self.process and self.process.poll() is None:
            self.process.terminate()

    def download(self, job: DownloadJob, progress_callback, cancel_callback):
        # gdown can be used as a CLI tool: gdown <url> -O <output_path>
        output_path = os.path.join(job.folder, job.filename)
        
        cmd = [
            "gdown",
            job.url,
            "-O",
            output_path,
            "--fuzzy"
        ]
        
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )

            while True:
                if self._is_cancelled or cancel_callback():
                    if self.process:
                        self.process.terminate()
                        self.process.wait(timeout=3)
                    return "cancelled"
                
                if self.process.poll() is not None:
                    break
                
                line = self.process.stdout.readline()
                # gdown output is hard to parse for exact percent in CLI mode easily 
                # but we can at least show it's working
                if line:
                    # Optional: parse line for progress if possible
                    pass

            returncode = self.process.poll()
            if returncode == 0:
                progress_callback(100, "Done")
                return "completed"
            else:
                return f"failed with exit code {returncode}"
                
        except Exception as e:
            if self.process:
                self.process.terminate()
            return f"failed: {str(e)}"
        finally:
            self.process = None
