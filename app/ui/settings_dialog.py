from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QSpinBox, 
                             QDialogButtonBox, QFormLayout, QLineEdit, QCheckBox, QHBoxLayout, QComboBox, QTabWidget, QWidget, QTextEdit, QPushButton, QFileDialog)
from app.core.config import Config

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Cài đặt nâng cao")
        self.setMinimumWidth(550)
        self.setMinimumHeight(600)
        self.layout = QVBoxLayout(self)
        
        self.tabs = QTabWidget()
        self.layout.addWidget(self.tabs)

        # Tab 1: Chung & Tốc độ
        self.general_tab = QWidget()
        general_layout = QFormLayout(self.general_tab)
        
        self.concurrent_spin = QSpinBox()
        self.concurrent_spin.setRange(1, 10)
        self.concurrent_spin.setValue(Config.MAX_CONCURRENT_DOWNLOADS)
        general_layout.addRow("Số lượng tải đồng thời tối đa:", self.concurrent_spin)

        self.split_spin = QSpinBox()
        self.split_spin.setRange(1, 32)
        self.split_spin.setValue(Config.ARIA2_SPLIT)
        general_layout.addRow("Số kết nối mỗi server (split):", self.split_spin)

        self.max_conn_spin = QSpinBox()
        self.max_conn_spin.setRange(1, 32)
        self.max_conn_spin.setValue(Config.ARIA2_MAX_CONNECTIONS)
        general_layout.addRow("Số kết nối tối đa:", self.max_conn_spin)

        self.speed_limit_input = QLineEdit()
        self.speed_limit_input.setPlaceholderText("Ví dụ: 500K, 1M, 2M (0 là không giới hạn)")
        self.speed_limit_input.setText(Config.SPEED_LIMIT)
        general_layout.addRow("Giới hạn tốc độ tải (tổng):", self.speed_limit_input)
        
        self.tabs.addTab(self.general_tab, "Chung")

        # Tab 2: Hẹn giờ
        self.schedule_tab = QWidget()
        schedule_layout = QFormLayout(self.schedule_tab)
        
        self.schedule_checkbox = QCheckBox("Kích hoạt hẹn giờ tải xuống")
        self.schedule_checkbox.setChecked(Config.SCHEDULE_ENABLED)
        schedule_layout.addRow(self.schedule_checkbox)

        self.time_layout = QHBoxLayout()
        self.start_time_input = QLineEdit(Config.SCHEDULE_START)
        self.start_time_input.setPlaceholderText("HH:mm")
        self.end_time_input = QLineEdit(Config.SCHEDULE_END)
        self.end_time_input.setPlaceholderText("HH:mm")
        self.time_layout.addWidget(QLabel("Từ:"))
        self.time_layout.addWidget(self.start_time_input)
        self.time_layout.addWidget(QLabel("Đến:"))
        self.time_layout.addWidget(self.end_time_input)
        schedule_layout.addRow("Khoảng thời gian:", self.time_layout)
        
        self.tabs.addTab(self.schedule_tab, "Hẹn giờ")

        # Tab 3: Proxy & Xác thực
        self.network_tab = QWidget()
        network_layout = QVBoxLayout(self.network_tab)
        
        form_layout = QFormLayout()
        self.proxy_checkbox = QCheckBox("Sử dụng Proxy")
        self.proxy_checkbox.setChecked(Config.PROXY_ENABLED)
        form_layout.addRow(self.proxy_checkbox)
        
        self.proxy_type = QComboBox()
        self.proxy_type.addItems(["HTTP", "SOCKS5"])
        self.proxy_type.setCurrentText(Config.PROXY_TYPE)
        form_layout.addRow("Loại Proxy mặc định:", self.proxy_type)
        
        self.proxy_host = QLineEdit(Config.PROXY_HOST)
        self.proxy_port = QLineEdit(Config.PROXY_PORT)
        host_port_layout = QHBoxLayout()
        host_port_layout.addWidget(self.proxy_host, 3)
        host_port_layout.addWidget(QLabel(":"))
        host_port_layout.addWidget(self.proxy_port, 1)
        form_layout.addRow("Proxy đơn lẻ:", host_port_layout)
        
        self.proxy_user = QLineEdit(Config.PROXY_USER)
        self.proxy_pass = QLineEdit(Config.PROXY_PASS)
        self.proxy_pass.setEchoMode(QLineEdit.Password)
        form_layout.addRow("User Proxy:", self.proxy_user)
        form_layout.addRow("Pass Proxy:", self.proxy_pass)
        network_layout.addLayout(form_layout)
        
        network_layout.addWidget(QLabel("<b>Danh sách Proxy (Xoay vòng):</b>"))
        self.proxy_list_text = QTextEdit()
        self.proxy_list_text.setPlaceholderText("host:port hoặc host:port:user:pass (mỗi dòng một proxy)")
        # Chuyển đổi Config.PROXY_LIST sang text
        proxy_lines = []
        for p in Config.PROXY_LIST:
            line = f"{p['host']}:{p['port']}"
            if p.get('user') and p.get('pass'):
                line += f":{p['user']}:{p['pass']}"
            proxy_lines.append(line)
        self.proxy_list_text.setText("\n".join(proxy_lines))
        network_layout.addWidget(self.proxy_list_text)
        
        self.import_proxy_btn = QPushButton("Nhập từ file .txt")
        self.import_proxy_btn.clicked.connect(self.import_proxy_list)
        network_layout.addWidget(self.import_proxy_btn)
        
        network_layout.addWidget(QLabel("<hr>"))
        
        auth_form = QFormLayout()
        self.auth_user = QLineEdit(Config.AUTH_USER)
        self.auth_pass = QLineEdit(Config.AUTH_PASS)
        self.auth_pass.setEchoMode(QLineEdit.Password)
        auth_form.addRow("User Server (HTTP/FTP):", self.auth_user)
        auth_form.addRow("Pass Server (HTTP/FTP):", self.auth_pass)
        network_layout.addLayout(auth_form)
        
        self.tabs.addTab(self.network_tab, "Mạng & Tài khoản")

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)

    def import_proxy_list(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Chọn file proxy", "", "Text Files (*.txt)")
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    self.proxy_list_text.append(content)
            except Exception as e:
                print(f"Lỗi đọc file proxy: {e}")

    def get_settings(self):
        # Xử lý danh sách proxy từ text edit
        raw_list = self.proxy_list_text.toPlainText().strip().split("\n")
        processed_list = []
        for line in raw_list:
            parts = line.strip().split(":")
            if len(parts) >= 2:
                proxy_obj = {
                    "host": parts[0],
                    "port": parts[1]
                }
                if len(parts) >= 4:
                    proxy_obj["user"] = parts[2]
                    proxy_obj["pass"] = parts[3]
                processed_list.append(proxy_obj)
                
        return {
            "max_concurrent": self.concurrent_spin.value(),
            "aria2_split": self.split_spin.value(),
            "aria2_max_connections": self.max_conn_spin.value(),
            "speed_limit": self.speed_limit_input.text().strip(),
            "schedule_enabled": self.schedule_checkbox.isChecked(),
            "schedule_start": self.start_time_input.text().strip(),
            "schedule_end": self.end_time_input.text().strip(),
            "proxy_enabled": self.proxy_checkbox.isChecked(),
            "proxy_type": self.proxy_type.currentText(),
            "proxy_host": self.proxy_host.text().strip(),
            "proxy_port": self.proxy_port.text().strip(),
            "proxy_user": self.proxy_user.text().strip(),
            "proxy_pass": self.proxy_pass.text().strip(),
            "proxy_list": processed_list,
            "auth_user": self.auth_user.text().strip(),
            "auth_pass": self.auth_pass.text().strip()
        }
