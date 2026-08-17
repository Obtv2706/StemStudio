from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSlider
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon


class PlayerControls(QWidget):
    play_clicked = Signal()
    pause_clicked = Signal()
    stop_clicked = Signal()
    seek_requested = Signal(int)
    volume_changed = Signal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration_ms = 0
        self.position_ms = 0
        self.is_playing = False
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(10)
        
        self.play_btn = QPushButton("▶")
        self.play_btn.setFixedSize(40, 40)
        self.play_btn.setToolTip("Reproducir")
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #5B8FA8;
                color: #0F1215;
                border-radius: 20px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6FA3BC;
            }
            QPushButton:pressed {
                background-color: #4A7D96;
            }
        """)
        self.play_btn.clicked.connect(self._on_play_clicked)
        layout.addWidget(self.play_btn)
        
        self.stop_btn = QPushButton("■")
        self.stop_btn.setFixedSize(36, 36)
        self.stop_btn.setToolTip("Detener")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #252C33;
                color: #D0D4D8;
                border-radius: 18px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2A3038;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_clicked.emit)
        layout.addWidget(self.stop_btn)
        
        self.time_label = QLabel("0:00")
        self.time_label.setStyleSheet("color: #D0D4D8; font-size: 12px;")
        self.time_label.setFixedWidth(45)
        layout.addWidget(self.time_label)
        
        self.seek_slider = QSlider(Qt.Horizontal)
        self.seek_slider.setRange(0, 1000)
        self.seek_slider.setValue(0)
        self.seek_slider.setToolTip("Posición")
        self.seek_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #2A3038;
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #5B8FA8;
                width: 14px;
                height: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }
            QSlider::sub-page:horizontal {
                background: #5B8FA8;
                border-radius: 3px;
            }
        """)
        self.seek_slider.sliderMoved.connect(self._on_seek_moved)
        self.seek_slider.sliderPressed.connect(self._on_seek_pressed)
        self.seek_slider.sliderReleased.connect(self._on_seek_released)
        layout.addWidget(self.seek_slider, 1)
        
        self.duration_label = QLabel("0:00")
        self.duration_label.setStyleSheet("color: #7A818A; font-size: 12px;")
        self.duration_label.setFixedWidth(45)
        layout.addWidget(self.duration_label)
        
        self._seeking = False
    
    def _on_play_clicked(self):
        if self.is_playing:
            self.pause_clicked.emit()
        else:
            self.play_clicked.emit()
    
    def _on_seek_moved(self, value):
        if self.duration_ms > 0:
            position_ms = int(value * self.duration_ms / 1000)
            self._update_time_label(position_ms)
    
    def _on_seek_pressed(self):
        self._seeking = True
    
    def _on_seek_released(self):
        self._seeking = False
        value = self.seek_slider.value()
        if self.duration_ms > 0:
            position_ms = int(value * self.duration_ms / 1000)
            self.seek_requested.emit(position_ms)
    
    def set_position(self, position_ms):
        self.position_ms = position_ms
        if not self._seeking and self.duration_ms > 0:
            value = int(position_ms * 1000 / self.duration_ms)
            self.seek_slider.blockSignals(True)
            self.seek_slider.setValue(value)
            self.seek_slider.blockSignals(False)
        self._update_time_label(position_ms)
    
    def set_duration(self, duration_ms):
        self.duration_ms = duration_ms
        self._update_duration_label(duration_ms)
    
    def set_playing(self, playing):
        self.is_playing = playing
        if playing:
            self.play_btn.setText("⏸")
            self.play_btn.setToolTip("Pausar")
        else:
            self.play_btn.setText("▶")
            self.play_btn.setToolTip("Reproducir")
    
    def _update_time_label(self, ms):
        seconds = ms // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        self.time_label.setText(f"{minutes}:{seconds:02d}")
    
    def _update_duration_label(self, ms):
        seconds = ms // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        self.duration_label.setText(f"{minutes}:{seconds:02d}")
    
    def reset(self):
        self.position_ms = 0
        self.duration_ms = 0
        self.is_playing = False
        self.seek_slider.setValue(0)
        self.time_label.setText("0:00")
        self.duration_label.setText("0:00")
        self.play_btn.setText("▶")
