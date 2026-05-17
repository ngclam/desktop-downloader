from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QHBoxLayout, QWidget
from PySide6.QtCore import Qt, Signal
from app.core.models import DownloadJob, DownloadStatus

class DownloadTable(QTableWidget):
    pause_requested = Signal(int)
    resume_requested = Signal(int)
    cancel_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self):
        super().__init__()
        self.setColumnCount(9)
        self.setHorizontalHeaderLabels([
            "ID", "Tên File", "Phân loại", "Tiến độ %", "Trạng thái", "Tốc độ", "Lỗi", "URL", "Thao tác"
        ])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.horizontalHeader().setSectionResizeMode(8, QHeaderView.Fixed)
        self.setColumnWidth(8, 280)
        self.setColumnHidden(0, True)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        
        # Bật tính năng sắp xếp
        self.setSortingEnabled(True)

    def update_jobs(self, jobs, search_text="", filter_category="Tất cả", filter_status="Tất cả"):
        self.setSortingEnabled(False) # Tạm tắt để tránh xung đột khi update dữ liệu
        
        # Lọc danh sách trước khi hiển thị
        filtered_jobs = []
        for job in jobs:
            match_search = search_text.lower() in job.filename.lower() or search_text.lower() in job.url.lower()
            match_cat = filter_category == "Tất cả" or job.category == filter_category
            match_status = filter_status == "Tất cả" or job.status.value == filter_status
            
            if match_search and match_cat and match_status:
                filtered_jobs.append(job)

        self.setRowCount(len(filtered_jobs))
        for i, job in enumerate(filtered_jobs):
            # ID (Ẩn)
            self.setItem(i, 0, QTableWidgetItem(str(job.id)))
            
            # Tên File
            self.setItem(i, 1, QTableWidgetItem(job.filename))
            
            # Phân loại
            self.setItem(i, 2, QTableWidgetItem(job.category))
            
            # Tiến độ
            prog_item = QTableWidgetItem()
            prog_item.setData(Qt.DisplayRole, job.progress) # Dùng DisplayRole với int để sắp xếp đúng
            prog_item.setText(f"{job.progress}%")
            self.setItem(i, 3, prog_item)
            
            # Trạng thái
            self.setItem(i, 4, QTableWidgetItem(job.status.value))
            
            # Tốc độ
            self.setItem(i, 5, QTableWidgetItem(job.speed))
            
            # Lỗi
            self.setItem(i, 6, QTableWidgetItem(job.error_message))
            
            # URL
            self.setItem(i, 7, QTableWidgetItem(job.url))
            
            # Thao tác
            actions_widget = QWidget()
            layout = QHBoxLayout(actions_widget)
            layout.setContentsMargins(2, 2, 2, 2)
            layout.setSpacing(5)

            pause_btn = QPushButton("Tạm dừng")
            resume_btn = QPushButton("Tiếp tục")
            cancel_btn = QPushButton("Hủy")
            delete_btn = QPushButton("Xóa")

            pause_btn.setEnabled(job.status == DownloadStatus.DOWNLOADING)
            resume_btn.setEnabled(job.status in [DownloadStatus.PAUSED, DownloadStatus.FAILED, DownloadStatus.CANCELLED])
            cancel_btn.setEnabled(job.status in [DownloadStatus.PENDING, DownloadStatus.DOWNLOADING, DownloadStatus.PAUSED])
            delete_btn.setEnabled(job.status in [DownloadStatus.COMPLETED, DownloadStatus.FAILED, DownloadStatus.CANCELLED, DownloadStatus.SKIPPED, DownloadStatus.PAUSED])

            pause_btn.clicked.connect(lambda checked, jid=job.id: self.pause_requested.emit(jid))
            resume_btn.clicked.connect(lambda checked, jid=job.id: self.resume_requested.emit(jid))
            cancel_btn.clicked.connect(lambda checked, jid=job.id: self.cancel_requested.emit(jid))
            delete_btn.clicked.connect(lambda checked, jid=job.id: self.delete_requested.emit(jid))

            layout.addWidget(pause_btn)
            layout.addWidget(resume_btn)
            layout.addWidget(cancel_btn)
            layout.addWidget(delete_btn)
            
            self.setCellWidget(i, 8, actions_widget)
            
        self.setSortingEnabled(True)

    def get_selected_job_ids(self):
        selected_rows = self.selectionModel().selectedRows()
        ids = []
        for row_index in selected_rows:
            id_item = self.item(row_index.row(), 0)
            if id_item:
                ids.append(int(id_item.text()))
        return ids
