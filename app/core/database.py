import sqlite3
import os
from datetime import datetime
from app.core.config import Config
from app.core.models import DownloadJob, DownloadStatus

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(Config.DATABASE_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                filename TEXT,
                folder TEXT,
                file_path TEXT,
                category TEXT,
                checksum TEXT,
                status TEXT,
                progress INTEGER DEFAULT 0,
                error_message TEXT,
                retry_count INTEGER DEFAULT 0,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        self.conn.commit()
        self._migrate_tables()

    def _migrate_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("PRAGMA table_info(downloads)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Add missing columns if they don't exist
        required_columns = {
            "file_path": "TEXT",
            "retry_count": "INTEGER DEFAULT 0",
            "error_message": "TEXT",
            "category": "TEXT DEFAULT 'Khác'",
            "checksum": "TEXT"
        }
        
        for col, type_info in required_columns.items():
            if col not in columns:
                cursor.execute(f"ALTER TABLE downloads ADD COLUMN {col} {type_info}")
        
        self.conn.commit()

    def add_job(self, job: DownloadJob):
        cursor = self.conn.cursor()
        file_path = os.path.join(job.folder, job.filename) if job.folder and job.filename else ""
        cursor.execute('''
            INSERT INTO downloads (url, filename, folder, file_path, category, checksum, status, progress, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (job.url, job.filename, job.folder, file_path, job.category, job.checksum, job.status.value, job.progress, job.created_at, job.updated_at))
        self.conn.commit()
        job.id = cursor.lastrowid
        job.file_path = file_path
        return job.id

    def update_job(self, job: DownloadJob):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE downloads 
            SET status = ?, progress = ?, error_message = ?, retry_count = ?, updated_at = ?
            WHERE id = ?
        ''', (job.status.value, job.progress, job.error_message, job.retry_count, datetime.now(), job.id))
        self.conn.commit()

    def get_all_jobs(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM downloads ORDER BY created_at DESC')
        rows = cursor.fetchall()
        jobs = []
        for row in rows:
            job = DownloadJob(
                id=row['id'],
                url=row['url'],
                filename=row['filename'],
                folder=row['folder'],
                file_path=row['file_path'] if 'file_path' in row.keys() else "",
                category=row['category'] if 'category' in row.keys() else "Khác",
                checksum=row['checksum'] if 'checksum' in row.keys() else "",
                status=DownloadStatus(row['status']),
                progress=row['progress'],
                error_message=row['error_message'],
                retry_count=row['retry_count'],
                created_at=datetime.fromisoformat(row['created_at']) if isinstance(row['created_at'], str) else row['created_at'],
                updated_at=datetime.fromisoformat(row['updated_at']) if isinstance(row['updated_at'], str) else row['updated_at']
            )
            jobs.append(job)
        return jobs

    def delete_job(self, job_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM downloads WHERE id = ?', (job_id,))
        self.conn.commit()
