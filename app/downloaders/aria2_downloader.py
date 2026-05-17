import subprocess
import re
import os
import signal
import random
from app.downloaders.base import BaseDownloader
from app.core.models import DownloadJob
from app.core.config import Config

class Aria2Downloader(BaseDownloader):
    def __init__(self):
        self.process = None
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True
        if self.process and self.process.poll() is None:
            self.process.terminate()

    def download(self, job: DownloadJob, progress_callback, cancel_callback):
        cmd = [
            "aria2c",
            "--continue=true",
            "--dir=" + job.folder,
            "--out=" + job.filename,
            "--summary-interval=1",
            f"--split={Config.ARIA2_SPLIT}",
            f"--max-connection-per-server={Config.ARIA2_MAX_CONNECTIONS}",
            "--min-split-size=1M",
            "--check-integrity=true",
            job.url
        ]
        
        # Thêm giới hạn tốc độ nếu có
        if Config.SPEED_LIMIT != "0":
            cmd.append(f"--max-download-limit={Config.SPEED_LIMIT}")
            
        # Thêm mã băm nếu có
        if job.checksum:
            cmd.append(f"--checksum={job.checksum}")
            
        # Thêm Proxy nếu có (Xoay vòng hoặc dùng host mặc định)
        if Config.PROXY_ENABLED:
            proxy = None
            if Config.PROXY_LIST:
                proxy = random.choice(Config.PROXY_LIST)
            elif Config.PROXY_HOST and Config.PROXY_PORT:
                proxy = {
                    "host": Config.PROXY_HOST,
                    "port": Config.PROXY_PORT,
                    "user": Config.PROXY_USER,
                    "pass": Config.PROXY_PASS
                }
            
            if proxy:
                proxy_url = f"{Config.PROXY_TYPE.lower()}://{proxy['host']}:{proxy['port']}"
                cmd.append(f"--all-proxy={proxy_url}")
                if proxy.get('user'):
                    cmd.append(f"--all-proxy-user={proxy['user']}")
                if proxy.get('pass'):
                    cmd.append(f"--all-proxy-passwd={proxy['pass']}")
        
        # Thêm xác thực Server nếu có
        if Config.AUTH_USER:
            cmd.append(f"--http-user={Config.AUTH_USER}")
        if Config.AUTH_PASS:
            cmd.append(f"--http-passwd={Config.AUTH_PASS}")
        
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
            
            prog_re = re.compile(r'\((\d+)%\)')
            speed_re = re.compile(r'SPD:([^ ]+)')

            while True:
                if self._is_cancelled or cancel_callback():
                    self.cancel() # Ensure process is terminated
                    if self.process:
                        self.process.wait(timeout=3)
                    return "cancelled"
                
                if self.process.poll() is not None:
                    break
                
                line = self.process.stdout.readline()
                if line:
                    prog_match = prog_re.search(line)
                    speed_match = speed_re.search(line)
                    
                    percent = int(prog_match.group(1)) if prog_match else None
                    speed = speed_match.group(1) if speed_match else None
                    
                    if percent is not None or speed is not None:
                        progress_callback(percent or job.progress, speed or "0 KB/s")

            returncode = self.process.poll()
            if returncode == 0:
                return "completed"
            else:
                return f"failed with exit code {returncode}"
                
        except FileNotFoundError:
            return "failed: aria2c not found in PATH"
        except Exception as e:
            if self.process:
                self.process.terminate()
            return f"failed: {str(e)}"
        finally:
            if self.process and self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.process.kill()
            self.process = None
