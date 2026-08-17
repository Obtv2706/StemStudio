import os
import numpy as np
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer, QRect, Signal
from PySide6.QtGui import QPainter, QLinearGradient, QColor, QPen, QFont, QPolygonF
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtCore import QPointF
from config import STEM_COLORS


class WaveformWidget(QWidget):
    position_clicked = Signal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(150)
        self.setMaximumHeight(200)
        
        self.waveform_data = None
        self.spectrogram_data = None
        self.duration_ms = 0
        self.position_ms = 0
        self.is_playing = False
        
        self.show_spectrogram = False
        self.waveform_cache = None
        
        self._animation_timer = QTimer()
        self._animation_timer.timeout.connect(self._animate_playhead)
        
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.setAutoFillBackground(False)
        
    def set_waveform(self, audio_data, sample_rate=44100, duration_ms=0):
        if audio_data is None:
            return
        
        self.duration_ms = duration_ms
        
        width = self.width()
        if width < 100:
            width = 800
        
        self.waveform_data = self._calculate_waveform(audio_data, samples=width)
        self.spectrogram_data = self._calculate_spectrogram(audio_data)
        
        self.update()
    
    def set_position(self, position_ms):
        self.position_ms = position_ms
        self.update()
    
    def set_duration(self, duration_ms):
        self.duration_ms = duration_ms
        self.update()
    
    def set_playing(self, playing):
        self.is_playing = playing
        if playing:
            self._animation_timer.start(16)
        else:
            self._animation_timer.stop()
    
    def toggle_spectrogram(self):
        self.show_spectrogram = not self.show_spectrogram
        self.update()
    
    def _calculate_waveform(self, audio_data, samples=1000):
        if audio_data is None or len(audio_data) == 0:
            return np.zeros(samples)
        
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        chunk_size = max(1, len(audio_data) // samples)
        waveform = np.zeros(samples)
        
        for i in range(samples):
            start = i * chunk_size
            end = min(start + chunk_size, len(audio_data))
            if start < len(audio_data):
                chunk = audio_data[start:end]
                waveform[i] = np.max(np.abs(chunk))
        
        return waveform
    
    def _calculate_spectrogram(self, audio_data):
        return None
    
    def _animate_playhead(self):
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        width = rect.width()
        height = rect.height()
        
        painter.fillRect(rect, QColor(15, 18, 21))
        
        if self.waveform_data is not None and len(self.waveform_data) > 0:
            self._draw_waveform(painter, width, height)
        
        if self.duration_ms > 0:
            self._draw_playhead(painter, width, height)
        
        self._draw_time_markers(painter, width, height)
    
    def _draw_waveform(self, painter, width, height):
        center_y = height / 2
        max_height = height / 2 - 20
        
        points_top = []
        points_bottom = []
        
        step = max(1, width // len(self.waveform_data))
        
        for i, value in enumerate(self.waveform_data):
            x = int(i * width / len(self.waveform_data))
            h = value * max_height
            
            points_top.append(QPointF(x, center_y - h))
            points_bottom.append(QPointF(x, center_y + h))
        
        painter.setPen(QPen(QColor(0, 217, 255, 180), 2))
        
        for i in range(len(points_top) - 1):
            painter.drawLine(points_top[i], points_top[i + 1])
            painter.drawLine(points_bottom[i], points_bottom[i + 1])
        
        fill_gradient = QLinearGradient(0, center_y - max_height, 0, center_y + max_height)
        fill_gradient.setColorAt(0.0, QColor(0, 217, 255, 60))
        fill_gradient.setColorAt(0.5, QColor(138, 43, 226, 80))
        fill_gradient.setColorAt(1.0, QColor(0, 217, 255, 60))
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(fill_gradient)
        
        polygon = QPolygonF()
        for p in points_top:
            polygon.append(p)
        for p in reversed(points_bottom):
            polygon.append(p)
        
        painter.drawPolygon(polygon)
    
    def _draw_playhead(self, painter, width, height):
        if self.duration_ms <= 0:
            return
        
        x = int(self.position_ms * width / self.duration_ms)
        
        pen = QPen(QColor(0, 217, 255))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(x, 0, x, height)
        
        painter.setBrush(QColor(0, 217, 255))
        painter.setPen(Qt.NoPen)
        
        triangle = QPolygonF()
        triangle.append(QPointF(x - 6, 0))
        triangle.append(QPointF(x + 6, 0))
        triangle.append(QPointF(x, 12))
        painter.drawPolygon(triangle)
    
    def _draw_time_markers(self, painter, width, height):
        if self.duration_ms <= 0:
            return
        
        font = QFont("Segoe UI", 8)
        painter.setFont(font)
        painter.setPen(QColor(122, 129, 138))
        
        intervals = 4
        for i in range(intervals + 1):
            x = int(i * width / intervals)
            time_ms = int(i * self.duration_ms / intervals)
            
            minutes = time_ms // 60000
            seconds = (time_ms % 60000) // 1000
            
            text = f"{minutes}:{seconds:02d}"
            painter.drawText(x + 4, height - 4, text)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.duration_ms > 0:
            x = event.position().x()
            position_ms = int(x * self.duration_ms / self.width())
            self.position_clicked.emit(position_ms)
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update()
