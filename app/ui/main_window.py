from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox, QSystemTrayIcon, QMenu, QLineEdit, QComboBox, QLabel
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import Qt
from app.ui.link_input import LinkInput
from app.ui.download_table import DownloadTable
from app.ui.settings_dialog import SettingsDialog
from app.core.database import Database
from app.services.download_manager import DownloadManager
from app.core.config import Config
from app.core.models import DownloadStatus
import sys

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Trình quản lý tải xuống")
        self.resize(1000, 550)
        self.center_on_screen()

        self.db = Database()
        self.manager = DownloadManager(self.db)
        self.is_dark_mode = False

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Thanh công cụ trên cùng
        self.top_bar = QHBoxLayout()
        
        self.dark_mode_btn = QPushButton("Chế độ tối")
        self.dark_mode_btn.setCheckable(True)
        self.dark_mode_btn.clicked.connect(self.toggle_dark_mode)
        
        self.settings_btn = QPushButton("Cài đặt")
        
        self.top_bar.addWidget(self.dark_mode_btn)
        self.top_bar.addStretch()
        self.top_bar.addWidget(self.settings_btn)
        self.layout.addLayout(self.top_bar)

        self.link_input = LinkInput()
        self.layout.addWidget(self.link_input)

        # Thanh Tìm kiếm và Lọc
        self.filter_bar = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Tìm kiếm theo tên file hoặc URL...")
        self.search_input.textChanged.connect(self.refresh_table)
        
        self.category_filter = QComboBox()
        self.category_filter.addItems(["Tất cả", "Video", "Nhạc", "Tài liệu", "Nén", "Ứng dụng", "Ảnh", "Khác"])
        self.category_filter.currentTextChanged.connect(self.refresh_table)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("Tất cả")
        for status in DownloadStatus:
            self.status_filter.addItem(status.value)
        self.status_filter.currentTextChanged.connect(self.refresh_table)
        
        self.filter_bar.addWidget(QLabel("Tìm kiếm:"))
        self.filter_bar.addWidget(self.search_input, 2)
        self.filter_bar.addWidget(QLabel("Loại:"))
        self.filter_bar.addWidget(self.category_filter)
        self.filter_bar.addWidget(QLabel("Trạng thái:"))
        self.filter_bar.addWidget(self.status_filter)
        self.layout.addLayout(self.filter_bar)

        self.table = DownloadTable()
        self.layout.addWidget(self.table)

        # Cài đặt System Tray
        self.setup_tray()

        # Kết nối tín hiệu
        self.link_input.start_btn.clicked.connect(self.on_start_download)
        self.link_input.cancel_btn.clicked.connect(self.on_cancel_selected)
        self.manager.job_updated.connect(self.refresh_table)
        self.manager.download_finished.connect(self.show_notification)
        
        # Tín hiệu thao tác
        self.table.pause_requested.connect(self.manager.pause_job)
        self.table.resume_requested.connect(self.manager.resume_job)
        self.table.cancel_requested.connect(self.manager.cancel_job)
        self.table.delete_requested.connect(self.on_delete_job)
        self.settings_btn.clicked.connect(self.on_open_settings)

        # Tải lịch sử
        self.refresh_table()

    def center_on_screen(self):
        """Đưa cửa sổ ra giữa màn hình."""
        screen = self.screen()
        if screen:
            screen_geometry = screen.availableGeometry()
            window_geometry = self.frameGeometry()
            center_point = screen_geometry.center()
            window_geometry.moveCenter(center_point)
            self.move(window_geometry.topLeft())

    def toggle_dark_mode(self, checked):
        self.is_dark_mode = checked
        if self.is_dark_mode:
            self.dark_mode_btn.setText("Chế độ sáng")
            self.setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #2b2b2b;
                    color: #ffffff;
                }
                QHeaderView::section {
                    background-color: #3b3b3b;
                    color: #ffffff;
                    padding: 4px;
                    border: 1px solid #555555;
                }
                QTableWidget {
                    background-color: #2b2b2b;
                    color: #ffffff;
                    gridline-color: #555555;
                    selection-background-color: #4a90e2;
                }
                QTableWidget::item {
                    padding: 5px;
                }
                QTextEdit, QLineEdit, QSpinBox, QComboBox {
                    background-color: #3b3b3b;
                    color: #ffffff;
                    border: 1px solid #555555;
                    padding: 4px;
                }
                QComboBox QAbstractItemView {
                    background-color: #3b3b3b;
                    color: #ffffff;
                    selection-background-color: #4a90e2;
                }
                QPushButton {
                    background-color: #444444;
                    color: #ffffff;
                    border: 1px solid #555555;
                    padding: 6px 12px;
                }
                QPushButton:hover {
                    background-color: #555555;
                }
                QPushButton:disabled {
                    background-color: #2b2b2b;
                    color: #777777;
                }
                QMessageBox {
                    background-color: #2b2b2b;
                }
                QLabel {
                    color: #ffffff;
                }
            """)
        else:
            self.dark_mode_btn.setText("Chế độ tối")
            self.setStyleSheet("")

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        icon = self.style().standardIcon(self.style().StandardPixmap.SP_DriveNetIcon)
        self.tray_icon.setIcon(icon)
        
        tray_menu = QMenu()
        show_action = QAction("Hiện ứng dụng", self)
        show_action.triggered.connect(self.show_normal)
        
        quit_action = QAction("Thoát", self)
        quit_action.triggered.connect(self.force_quit)
        
        tray_menu.addAction(show_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        self.tray_icon.show()

    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.show_normal()

    def show_normal(self):
        self.show()
        self.activateWindow()

    def show_notification(self, title, message):
        self.tray_icon.showMessage(
            title,
            message,
            QSystemTrayIcon.MessageIcon.Information,
            3000
        )

    def force_quit(self):
        self.manager.shutdown()
        sys.exit()

    def on_open_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec():
            settings = dialog.get_settings()
            Config.MAX_CONCURRENT_DOWNLOADS = settings["max_concurrent"]
            Config.ARIA2_SPLIT = settings["aria2_split"]
            Config.ARIA2_MAX_CONNECTIONS = settings["aria2_max_connections"]
            Config.SPEED_LIMIT = settings["speed_limit"]
            Config.SCHEDULE_ENABLED = settings["schedule_enabled"]
            Config.SCHEDULE_START = settings["schedule_start"]
            Config.SCHEDULE_END = settings["schedule_end"]
            
            Config.PROXY_ENABLED = settings["proxy_enabled"]
            Config.PROXY_TYPE = settings["proxy_type"]
            Config.PROXY_HOST = settings["proxy_host"]
            Config.PROXY_PORT = settings["proxy_port"]
            Config.PROXY_USER = settings["proxy_user"]
            Config.PROXY_PASS = settings["proxy_pass"]
            Config.PROXY_LIST = settings["proxy_list"]
            
            Config.AUTH_USER = settings["auth_user"]
            Config.AUTH_PASS = settings["auth_pass"]
            
            self.manager.max_concurrent = Config.MAX_CONCURRENT_DOWNLOADS
            self.manager.check_scheduler() # Cập nhật trạng thái scheduler ngay lập tức
            QMessageBox.information(self, "Thông báo", "Đã cập nhật cài đặt thành công!")

    def on_start_download(self):
        raw_links = self.link_input.get_links() # Đây là list các string chứa url hoặc url|checksum
        folder = self.link_input.get_folder()

        if not raw_links:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập ít nhất một đường dẫn tải xuống hợp lệ.")
            return

        # Phân tách URL và Checksum (nếu có định dạng url|checksum=...)
        processed_jobs = []
        from app.services.storage_service import StorageService
        from app.core.models import DownloadJob
        
        for raw in raw_links:
            checksum = ""
            url = raw
            if "|" in raw:
                parts = raw.split("|")
                url = parts[0].strip()
                checksum_part = parts[1].strip()
                if checksum_part.startswith("checksum="):
                    checksum = checksum_part.replace("checksum=", "")
            
            filename = StorageService.get_filename_from_url(url)
            category = self.manager._get_category(filename)
            job = DownloadJob(
                url=url,
                filename=filename,
                folder=folder,
                category=category,
                checksum=checksum,
                status=DownloadStatus.PENDING
            )
            self.db.add_job(job)
            self.manager.queue.append(job.id)
        
        self.manager.process_queue()
        self.refresh_table()
        self.link_input.text_area.clear()

    def on_cancel_selected(self):
        ids = self.table.get_selected_job_ids()
        for job_id in ids:
            self.manager.cancel_job(job_id)
        self.refresh_table()

    def on_delete_job(self, job_id):
        reply = QMessageBox.question(
            self, "Xác nhận xóa",
            "Bạn có chắc chắn muốn xóa job này không?\n\nChọn 'Yes' để chỉ xóa lịch sử.\nChọn 'No' để xóa cả lịch sử VÀ file trên máy.\nChọn 'Cancel' để hủy thao tác.",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
        )

        if reply == QMessageBox.Yes:
            self.manager.delete_job(job_id, delete_file=False)
        elif reply == QMessageBox.No:
            self.manager.delete_job(job_id, delete_file=True)
        
        self.refresh_table()

    def refresh_table(self):
        jobs = self.db.get_all_jobs()
        for job in jobs:
            if job.id in self.manager.live_data:
                live = self.manager.live_data[job.id]
                job.progress = live["progress"]
                job.speed = live["speed"]
        
        # Truyền thêm các tham số lọc vào bảng
        self.table.update_jobs(
            jobs, 
            search_text=self.search_input.text(),
            filter_category=self.category_filter.currentText(),
            filter_status=self.status_filter.currentText()
        )

    def closeEvent(self, event):
        """Xử lý khi nhấn nút đóng - Thu nhỏ vào khay hệ thống."""
        if self.tray_icon.isVisible():
            self.hide()
            self.tray_icon.showMessage(
                "Desktop Downloader",
                "Ứng dụng vẫn đang chạy ngầm trong khay hệ thống.",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )
            event.ignore()
        else:
            self.manager.shutdown()
            event.accept()
