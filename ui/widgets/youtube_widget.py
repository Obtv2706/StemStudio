import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QProgressBar, QListWidget, QListWidgetItem, QMessageBox, QGroupBox,
    QScrollArea
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from config import YOUTUBE_DOWNLOAD_DIR, YOUTUBE_HISTORY_FILE
from utils.youtube_downloader import YouTubeDownloadThread


class YouTubeWidget(QWidget):
    file_ready = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.download_thread = None
        self._setup_ui()
        self._load_history()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("YouTube to MP3")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #5B8FA8;")
        layout.addWidget(title)
        
        subtitle = QLabel("Pega un link de YouTube, TikTok, Instagram, Facebook, SoundCloud y +1000 sitios para descargarlo como MP3 de alta calidad (320 kbps).")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #7A818A;")
        layout.addWidget(subtitle)
        
        download_group = QGroupBox("Nueva descarga")
        download_layout = QVBoxLayout(download_group)
        
        url_row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://youtube.com/watch?v=...")
        
        self.download_btn = QPushButton("⬇ Descargar")
        self.download_btn.setMinimumHeight(38)
        self.download_btn.setStyleSheet("""
            QPushButton {
                background-color: #5B8FA8;
                color: #0F1215;
                font-weight: bold;
                border-radius: 6px;
                padding: 8px 24px;
            }
            QPushButton:hover {
                background-color: #6FA3BC;
            }
            QPushButton:disabled {
                background-color: #252C33;
                color: #4A5058;
            }
        """)
        self.download_btn.clicked.connect(self._start_download)
        
        url_row.addWidget(self.url_input, 1)
        url_row.addWidget(self.download_btn)
        download_layout.addLayout(url_row)
        
        self.status_label = QLabel("Listo.")
        self.status_label.setStyleSheet("color: #7A818A; font-size: 11px;")
        download_layout.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        download_layout.addWidget(self.progress_bar)
        
        cancel_row = QHBoxLayout()
        cancel_row.addStretch()
        self.cancel_btn = QPushButton("✕ Cancelar")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self._cancel_download)
        cancel_row.addWidget(self.cancel_btn)
        download_layout.addLayout(cancel_row)
        
        layout.addWidget(download_group)
        
        history_group = QGroupBox("Historial de descargas")
        history_layout = QVBoxLayout(history_group)
        
        self.history_list = QListWidget()
        self.history_list.setStyleSheet("""
            QListWidget {
                background-color: #161B20;
                border: 1px solid #2A3038;
                border-radius: 4px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #1E242B;
            }
            QListWidget::item:selected {
                background-color: #1E242B;
                border-left: 3px solid #5B8FA8;
            }
        """)
        self.history_list.itemDoubleClicked.connect(self._use_downloaded_file)
        history_layout.addWidget(self.history_list, 1)
        
        buttons_row = QHBoxLayout()
        buttons_row.addStretch()
        
        self.open_folder_btn = QPushButton("📁 Abrir carpeta")
        self.open_folder_btn.clicked.connect(self._open_download_folder)
        buttons_row.addWidget(self.open_folder_btn)
        
        self.use_btn = QPushButton("✅ Usar en Stem Studio")
        self.use_btn.setStyleSheet("""
            QPushButton {
                background-color: #5B8FA8;
                color: #0F1215;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6FA3BC;
            }
        """)
        self.use_btn.clicked.connect(self._use_selected_file)
        buttons_row.addWidget(self.use_btn)
        
        history_layout.addLayout(buttons_row)
        
        layout.addWidget(history_group, 1)
    
    def _start_download(self):
        url = self.url_input.text().strip()
        
        if not url:
            QMessageBox.warning(self, "Error", "Pega un link primero.")
            return
        
        if self.download_thread and self.download_thread.isRunning():
            QMessageBox.warning(self, "Error", "Ya hay una descarga en curso.")
            return
        
        self.download_thread = YouTubeDownloadThread(url, YOUTUBE_DOWNLOAD_DIR, YOUTUBE_HISTORY_FILE)
        self.download_thread.progress.connect(self._on_progress)
        self.download_thread.finished.connect(self._on_finished)
        self.download_thread.error.connect(self._on_error)
        
        self.download_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.url_input.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("Iniciando descarga...")
        
        self.download_thread.start()
    
    def _cancel_download(self):
        if self.download_thread and self.download_thread.isRunning():
            self.download_thread.cancel()
            self.status_label.setText("Cancelando...")
    
    def _on_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)
    
    def _on_finished(self, filepath, title):
        self._reset_download_state()
        self.progress_bar.setValue(100)
        self.status_label.setText(f"Descargado: {title}")
        
        self.url_input.clear()
        self._load_history()
        
        self.file_ready.emit(filepath)
    
    def _on_error(self, error):
        self._reset_download_state()
        self.progress_bar.setValue(0)
        self.status_label.setText("Error en la descarga.")
        QMessageBox.warning(self, "Error de descarga", f"Error:\n{error}")
    
    def _reset_download_state(self):
        self.download_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.url_input.setEnabled(True)
    
    def _load_history(self):
        self.history_list.clear()
        
        if not os.path.exists(YOUTUBE_HISTORY_FILE):
            return
        
        try:
            import json
            with open(YOUTUBE_HISTORY_FILE, 'r', encoding='utf-8') as f:
                history = json.load(f)
            
            for entry in history:
                title = entry.get('title', 'Desconocido')
                filepath = entry.get('filepath', '')
                
                exists = "✅" if os.path.exists(filepath) else "❌"
                item = QListWidgetItem(f"{exists} {title}\n{filepath}")
                item.setData(Qt.UserRole, filepath)
                self.history_list.addItem(item)
        except Exception as e:
            pass
    
    def _get_selected_file(self):
        item = self.history_list.currentItem()
        if item:
            filepath = item.data(Qt.UserRole)
            if os.path.exists(filepath):
                return filepath
            QMessageBox.warning(self, "Error", "El archivo ya no existe.")
        return None
    
    def _use_selected_file(self):
        filepath = self._get_selected_file()
        if filepath:
            self.file_ready.emit(filepath)
    
    def _use_downloaded_file(self, item):
        filepath = item.data(Qt.UserRole)
        if filepath and os.path.exists(filepath):
            self.file_ready.emit(filepath)
    
    def _open_download_folder(self):
        os.makedirs(YOUTUBE_DOWNLOAD_DIR, exist_ok=True)
        os.startfile(YOUTUBE_DOWNLOAD_DIR)
