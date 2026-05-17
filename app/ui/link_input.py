from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
                             QPushButton, QFileDialog, QLabel, QLineEdit)
from app.core.config import Config

class LinkInput(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)

        self.label = QLabel("Dán các đường dẫn vào bên dưới (mỗi dòng một link) hoặc kéo thả file/link vào đây:")
        self.layout.addWidget(self.label)

        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("Hỗ trợ kéo thả link trực tiếp hoặc file .txt chứa danh sách link...")
        self.text_area.setAcceptDrops(True)
        self.text_area.installEventFilter(self)
        self.layout.addWidget(self.text_area)

        self.folder_layout = QHBoxLayout()
        self.folder_input = QLineEdit(Config.DEFAULT_DOWNLOAD_FOLDER)
        self.browse_btn = QPushButton("Chọn thư mục")
        self.browse_btn.clicked.connect(self.browse_folder)
        self.folder_layout.addWidget(self.folder_input)
        self.folder_layout.addWidget(self.browse_btn)
        self.layout.addLayout(self.folder_layout)

        self.btn_layout = QHBoxLayout()
        self.start_btn = QPushButton("Bắt đầu tải")
        self.cancel_btn = QPushButton("Hủy các mục đã chọn")
        self.btn_layout.addWidget(self.start_btn)
        self.btn_layout.addWidget(self.cancel_btn)
        self.layout.addLayout(self.btn_layout)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Chọn thư mục lưu file", self.folder_input.text())
        if folder:
            self.folder_input.setText(folder)

    def get_links(self):
        text = self.text_area.toPlainText()
        links = [line.strip() for line in text.split('\n') if line.strip()]
        # Unique links starting with http
        valid_links = []
        seen = set()
        for link in links:
            if (link.startswith("http://") or link.startswith("https://")) and link not in seen:
                valid_links.append(link)
                seen.add(link)
        return valid_links

    def get_folder(self):
        return self.folder_input.text()

    def eventFilter(self, source, event):
        if source is self.text_area:
            if event.type() == event.Type.DragEnter:
                if event.mimeData().hasUrls() or event.mimeData().hasText():
                    event.accept()
                    return True
            if event.type() == event.Type.Drop:
                if event.mimeData().hasUrls():
                    for url in event.mimeData().urls():
                        local_file = url.toLocalFile()
                        if local_file and local_file.endswith(".txt"):
                            try:
                                with open(local_file, "r", encoding="utf-8") as f:
                                    self.text_area.append(f.read())
                            except Exception as e:
                                print(f"Lỗi đọc file: {e}")
                        else:
                            self.text_area.append(url.toString())
                    event.accept()
                    return True
                elif event.mimeData().hasText():
                    self.text_area.append(event.mimeData().text())
                    event.accept()
                    return True
        return super().eventFilter(source, event)
