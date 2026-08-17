import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QComboBox, QProgressBar, QFileDialog,
    QMessageBox, QGroupBox, QStatusBar, QSizePolicy, QTabWidget,
    QMenu, QMenuBar
)
from PySide6.QtGui import QAction, QActionGroup, QDragEnterEvent, QDropEvent
from PySide6.QtCore import Qt, QThread, QUrl, QTimer

from config import (
    APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT,
    WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, SUPPORTED_AUDIO_FORMATS,
    DEMUCS_MODELS, DEFAULT_MODEL, EXPORT_FORMATS
)
from ui.widgets.waveform_widget import WaveformWidget
from ui.widgets.player_controls import PlayerControls
from ui.widgets.stem_mixer import StemMixer
from ui.widgets.preset_selector import PresetSelector
from ui.widgets.export_dialog import ExportDialog
from ui.widgets.youtube_widget import YouTubeWidget
from core.stem_processor import StemProcessor, StemProcessorThread
from core.audio_engine import AudioEngine
from core.exporter import Exporter, sanitize_filename
from utils.ffmpeg_manager import FFmpegManager
from utils.history_manager import HistoryManager
from utils.audio_utils import load_audio_samples, calculate_waveform


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        self.input_file = ""
        self.output_folder = ""
        self.current_model = DEFAULT_MODEL
        self.current_device = "auto"
        self.input_base_name = ""
        self.current_mix_name = "Mezcla"
        self.stem_files = {}
        self.stem_data = {}
        self.sample_rate = 44100
        
        self.processor_thread = None
        self.history = HistoryManager()
        self.ffmpeg_manager = FFmpegManager()
        self.audio_engine = AudioEngine()
        self.exporter = Exporter(self.ffmpeg_manager)
        
        self._setup_ui()
        self._connect_signals()
        self._load_settings()
        self._apply_stylesheet()
        
        self.setAcceptDrops(True)
    
    def _setup_ui(self):
        self._create_menu_bar()
        
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        self.stem_tab = self._create_stem_tab()
        self.tabs.addTab(self.stem_tab, "Separar Audio")
        
        self.youtube_widget = YouTubeWidget()
        self.youtube_widget.file_ready.connect(self._on_youtube_file_ready)
        self.tabs.addTab(self.youtube_widget, "YouTube to MP3")
        
        self._create_status_bar()
    
    def _create_menu_bar(self):
        menu_bar = self.menuBar()
        
        settings_menu = menu_bar.addMenu("Configuración")
        
        model_menu = settings_menu.addMenu("Modelo")
        
        self.model_actions = {}
        self.model_action_group = QActionGroup(self)
        self.model_action_group.setExclusive(True)
        
        for model_key, model_info in DEMUCS_MODELS.items():
            action = QAction(model_info["display"], self)
            action.setCheckable(True)
            action.setData(model_key)
            self.model_action_group.addAction(action)
            model_menu.addAction(action)
            self.model_actions[model_key] = action
            
            if model_key == DEFAULT_MODEL:
                action.setChecked(True)
        
        self.model_action_group.triggered.connect(self._on_model_action)
    
    def _on_model_action(self, action):
        self.current_model = action.data()
    
    def _create_stem_tab(self):
        tab = QWidget()
        main_layout = QVBoxLayout(tab)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        file_group = self._create_file_group()
        main_layout.addWidget(file_group)
        
        player_group = self._create_player_group()
        main_layout.addWidget(player_group)
        
        config_group = self._create_config_group()
        main_layout.addWidget(config_group)
        
        mixer_group = self._create_mixer_group()
        main_layout.addWidget(mixer_group, 1)
        
        return tab
    
    def _create_file_group(self):
        group = QGroupBox("Archivo")
        layout = QVBoxLayout(group)
        
        input_row = QHBoxLayout()
        input_label = QLabel("Entrada:")
        input_label.setFixedWidth(70)
        self.input_path_edit = QLineEdit()
        self.input_path_edit.setPlaceholderText("Selecciona o arrastra un archivo de audio...")
        self.input_path_edit.setReadOnly(True)
        
        self.input_btn = QPushButton("📁 Seleccionar")
        self.input_btn.setFixedWidth(110)
        self.input_btn.clicked.connect(self._select_input_file)
        
        input_row.addWidget(input_label)
        input_row.addWidget(self.input_path_edit, 1)
        input_row.addWidget(self.input_btn)
        layout.addLayout(input_row)
        
        output_row = QHBoxLayout()
        output_label = QLabel("Salida:")
        output_label.setFixedWidth(70)
        self.output_path_edit = QLineEdit()
        self.output_path_edit.setPlaceholderText("Se usará: [carpeta_del_archivo]/stems_output")
        self.output_path_edit.setReadOnly(True)
        
        self.output_btn = QPushButton("Cambiar...")
        self.output_btn.setFixedWidth(110)
        self.output_btn.clicked.connect(self._select_output_folder)
        
        output_row.addWidget(output_label)
        output_row.addWidget(self.output_path_edit, 1)
        output_row.addWidget(self.output_btn)
        layout.addLayout(output_row)
        
        return group
    
    def _create_player_group(self):
        group = QGroupBox("Reproductor")
        layout = QVBoxLayout(group)
        
        self.waveform_widget = WaveformWidget()
        layout.addWidget(self.waveform_widget)
        
        self.player_controls = PlayerControls()
        layout.addWidget(self.player_controls)
        
        return group
    
    def _create_config_group(self):
        group = QGroupBox("Procesamiento")
        layout = QVBoxLayout(group)
        
        buttons_row = QHBoxLayout()
        
        self.process_btn = QPushButton("🎵 Procesar Audio")
        self.process_btn.setMinimumHeight(38)
        self.process_btn.setStyleSheet("""
            QPushButton {
                background-color: #5B8FA8;
                color: #0F1215;
                font-weight: bold;
                font-size: 13px;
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
        self.process_btn.clicked.connect(self._start_processing)
        buttons_row.addWidget(self.process_btn)
        
        self.cancel_btn = QPushButton("✕ Cancelar")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self._cancel_processing)
        buttons_row.addWidget(self.cancel_btn)
        
        buttons_row.addStretch()
        layout.addLayout(buttons_row)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Listo")
        self.progress_label.setStyleSheet("color: #7A818A; font-size: 11px;")
        layout.addWidget(self.progress_label)
        
        return group
    
    def _create_mixer_group(self):
        group = QGroupBox("Mezclador de Stems")
        layout = QVBoxLayout(group)
        
        header = QHBoxLayout()
        self.preset_selector = PresetSelector()
        header.addStretch()
        header.addWidget(self.preset_selector)
        layout.addLayout(header)
        
        self.stem_mixer = StemMixer()
        layout.addWidget(self.stem_mixer)
        
        export_row = QHBoxLayout()
        export_row.addStretch()
        
        self.export_stems_btn = QPushButton("📂 Exportar Stems")
        self.export_stems_btn.setMinimumHeight(38)
        self.export_stems_btn.setEnabled(False)
        self.export_stems_btn.clicked.connect(self._export_stems)
        export_row.addWidget(self.export_stems_btn)
        
        self.export_mix_btn = QPushButton("📤 Exportar Mezcla")
        self.export_mix_btn.setMinimumHeight(38)
        self.export_mix_btn.setStyleSheet("""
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
        self.export_mix_btn.setEnabled(False)
        self.export_mix_btn.clicked.connect(self._export_mix)
        export_row.addWidget(self.export_mix_btn)
        
        layout.addLayout(export_row)
        
        return group
    
    def _create_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Listo")
    
    def _connect_signals(self):
        self.player_controls.play_clicked.connect(self._play_audio)
        self.player_controls.pause_clicked.connect(self._pause_audio)
        self.player_controls.stop_clicked.connect(self._stop_audio)
        self.player_controls.seek_requested.connect(self._seek_audio)
        
        self.audio_engine.position_changed.connect(self.player_controls.set_position)
        self.audio_engine.duration_changed.connect(self.player_controls.set_duration)
        self.audio_engine.state_changed.connect(self._on_audio_state_changed)
        
        self.waveform_widget.position_clicked.connect(self._seek_audio)
        
        self.preset_selector.preset_selected.connect(self._apply_preset)
        self.stem_mixer.volumes_changed.connect(self._on_volumes_changed)
    
    def _apply_stylesheet(self):
        style_path = os.path.join(os.path.dirname(__file__), "styles", "dark_theme.qss")
        if os.path.exists(style_path):
            with open(style_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        else:
            self.setStyleSheet(self._get_default_stylesheet())
    
    def _get_default_stylesheet(self):
        return """
            QWidget { background-color: #0F1215; color: #D0D4D8; }
            QGroupBox { 
                color: #5B8FA8; 
                border: 1px solid #2A3038; 
                border-radius: 6px; 
                margin-top: 12px; 
                padding-top: 12px; 
                font-weight: bold;
            }
            QGroupBox::title { 
                subcontrol-origin: margin; 
                subcontrol-position: top left; 
                left: 10px; 
                padding: 0 5px; 
            }
            QPushButton { 
                background-color: #252C33; 
                border: 1px solid #2A3038; 
                border-radius: 4px; 
                padding: 8px 16px; 
                color: #D0D4D8; 
            }
            QPushButton:hover { background-color: #2A3038; border: 1px solid #5B8FA8; }
            QPushButton:pressed { background-color: #5B8FA8; color: #0F1215; }
            QLineEdit { 
                background-color: #1E242B; 
                border: 1px solid #2A3038; 
                border-radius: 4px; 
                padding: 6px; 
                color: #D0D4D8; 
            }
            QLineEdit:focus { border: 1px solid #5B8FA8; }
            QComboBox { 
                background-color: #1E242B; 
                border: 1px solid #2A3038; 
                border-radius: 4px; 
                padding: 6px 10px; 
                color: #D0D4D8; 
            }
            QProgressBar {
                background-color: #161B20;
                border: none;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #5B8FA8, stop:1 #9B7088);
                border-radius: 4px;
            }
        """
    
    def _load_settings(self):
        last_settings = self.history.get_last_settings()
        
        if last_settings.get("model"):
            model = last_settings["model"]
            self.current_model = model
            if model in self.model_actions:
                self.model_actions[model].setChecked(True)
        
        if last_settings.get("output_folder"):
            self.output_folder = last_settings["output_folder"]
            self.output_path_edit.setText(self.output_folder)
        
        custom_presets = self.history.get_custom_presets()
        self.preset_selector.load_custom_presets(custom_presets)
        
        geometry = self.history.get_window_geometry()
        if geometry:
            self.resize(geometry.get("width", WINDOW_WIDTH), geometry.get("height", WINDOW_HEIGHT))
    
    def _save_settings(self):
        settings = {
            "model": self.current_model,
            "output_folder": self.output_folder
        }
        self.history.save_last_settings(settings)
        
        self.history.save_window_geometry(self.width(), self.height(), self.isMaximized())
    
    def _select_input_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo de audio",
            "",
            ";;".join(SUPPORTED_AUDIO_FORMATS)
        )
        
        if file_path:
            self._load_input_file(file_path)
    
    def _load_input_file(self, file_path):
        self.input_file = file_path
        self.input_base_name = os.path.splitext(os.path.basename(file_path))[0]
        self.input_path_edit.setText(file_path)
        
        self.output_folder = os.path.join(os.path.dirname(file_path), "stems_output")
        self.output_path_edit.setText(self.output_folder)
        
        try:
            audio_data, sr = load_audio_samples(file_path)
            if audio_data is not None:
                self.sample_rate = sr
                
                import soundfile as sf
                info = sf.info(file_path)
                duration_ms = int(info.duration * 1000)
                
                waveform = calculate_waveform(audio_data, samples=500)
                self.waveform_widget.set_waveform(waveform, sr, duration_ms)
                self.waveform_widget.set_duration(duration_ms)
                
                self.audio_engine.load_file(file_path)
                
                self.status_bar.showMessage(f"Archivo cargado: {os.path.basename(file_path)}")
                self.history.add_recent_file(file_path, self.current_model, self.current_device)
        except Exception as e:
            self.status_bar.showMessage(f"Error al cargar archivo: {str(e)}")
    
    def _select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta de salida"
        )
        
        if folder:
            self.output_folder = folder
            self.output_path_edit.setText(folder)
            self.history.add_recent_output_folder(folder)
    
    def _start_processing(self):
        if not self.input_file:
            QMessageBox.warning(self, "Error", "Selecciona un archivo de audio primero.")
            return
        
        if not self.output_folder:
            QMessageBox.warning(self, "Error", "Selecciona una carpeta de salida.")
            return
        
        if not os.path.exists(self.input_file):
            QMessageBox.warning(self, "Error", "El archivo de entrada no existe.")
            return
        
        os.makedirs(self.output_folder, exist_ok=True)
        
        self.process_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        
        self.current_device = "auto"
        
        self.processor_thread = StemProcessorThread(
            self.input_file,
            self.output_folder,
            self.current_model,
            self.current_device
        )
        
        self.processor_thread.progress_changed.connect(self._on_processing_progress)
        self.processor_thread.processing_finished.connect(self._on_processing_finished)
        self.processor_thread.processing_error.connect(self._on_processing_error)
        self.processor_thread.start()
        
        self.status_bar.showMessage("Procesando...")
    
    def _on_processing_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.progress_label.setText(message)
    
    def _on_processing_finished(self, success, error, result):
        self.process_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        
        if success and result:
            self.stem_files = result.get("stem_files", {})
            self.stem_data = result.get("stems", {})
            self.sample_rate = result.get("sample_rate", 44100)
            
            if self.stem_files:
                self.stem_mixer.set_stems(list(self.stem_files.keys()))
                self.audio_engine.load_stems(self.stem_files)
                self.waveform_widget.set_duration(self.audio_engine.get_duration())
                self.export_mix_btn.setEnabled(True)
                self.export_stems_btn.setEnabled(True)
            
            output_dir = result.get("output_dir", self.output_folder)
            self.status_bar.showMessage(f"Procesamiento completado: {output_dir}")
        else:
            self.status_bar.showMessage(f"Error: {error}")
    
    def _on_processing_error(self, error):
        self.process_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.status_bar.showMessage(f"Error: {error}")
        QMessageBox.warning(self, "Error", f"Error en el procesamiento:\n{error}")
    
    def _cancel_processing(self):
        if self.processor_thread and self.processor_thread.isRunning():
            self.processor_thread.cancel()
            self.processor_thread.terminate()
            self.processor_thread.wait()
            
        self.process_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_label.setText("Cancelado")
        self.status_bar.showMessage("Procesamiento cancelado")
    
    def _play_audio(self):
        self.audio_engine.play()
        self.waveform_widget.set_playing(True)
        self.player_controls.set_playing(True)
    
    def _pause_audio(self):
        self.audio_engine.pause()
        self.waveform_widget.set_playing(False)
        self.player_controls.set_playing(False)
    
    def _stop_audio(self):
        self.audio_engine.stop()
        self.waveform_widget.set_playing(False)
        self.waveform_widget.set_position(0)
        self.player_controls.set_playing(False)
        self.player_controls.reset()
    
    def _seek_audio(self, position_ms):
        self.audio_engine.seek(position_ms)
        self.waveform_widget.set_position(position_ms)
    
    def _on_audio_state_changed(self, state):
        if state == "playing":
            self.player_controls.set_playing(True)
            self.waveform_widget.set_playing(True)
        elif state in ("paused", "stopped", "finished"):
            self.player_controls.set_playing(False)
            self.waveform_widget.set_playing(False)
    
    def _apply_preset(self, preset_name, volumes):
        self.current_mix_name = preset_name
        self.stem_mixer.set_volumes(volumes)
        self.status_bar.showMessage(f"Preset aplicado: {preset_name}")
    
    def _on_volumes_changed(self, volumes):
        for stem_name, volume in volumes.items():
            self.audio_engine.set_volume(stem_name, volume)
    
    def _export_mix(self):
        if not self.stem_data:
            QMessageBox.warning(self, "Error", "No hay stems para exportar. Procesa un archivo primero.")
            return
        
        volumes = self.stem_mixer.get_volumes()
        
        dialog = ExportDialog(
            list(self.stem_data.keys()),
            volumes,
            self.input_base_name,
            self.current_mix_name,
            self
        )
        if dialog.exec() == ExportDialog.Accepted:
            settings = dialog.get_export_settings()
            
            format_info = EXPORT_FORMATS.get(settings["format"], EXPORT_FORMATS["WAV"])
            ext = format_info["ext"]
            
            default_name = sanitize_filename(settings.get("filename", "export")) or "export"
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Guardar mezcla",
                os.path.join(self.output_folder, f"{default_name}.{ext}"),
                f"{settings['format']} (*.{ext})"
            )
            
            if file_path:
                self.status_bar.showMessage("Exportando mezcla...")
                
                result = self.exporter.export_mix(
                    self.stem_data,
                    volumes,
                    self.sample_rate,
                    file_path,
                    settings["format"],
                    settings["quality"]
                )
                
                if result:
                    self.status_bar.showMessage(f"Mezcla exportada: {file_path}")
                    QMessageBox.information(self, "Exportación completada", f"Archivo guardado:\n{file_path}")
                else:
                    self.status_bar.showMessage("Error en la exportación")
    
    def _export_stems(self):
        if not self.stem_data:
            QMessageBox.warning(self, "Error", "No hay stems para exportar. Procesa un archivo primero.")
            return
        
        folder = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta para exportar stems"
        )
        
        if folder:
            self.status_bar.showMessage("Exportando stems individuales...")
            
            result = self.exporter.export_stems(
                self.stem_data,
                self.sample_rate,
                folder,
                "WAV"
            )
            
            if result:
                self.status_bar.showMessage(f"Stems exportados a: {folder}")
                QMessageBox.information(self, "Exportación completada", f"Stems guardados en:\n{folder}")
    
    def _on_youtube_file_ready(self, file_path):
        self.tabs.setCurrentWidget(self.stem_tab)
        self._load_input_file(file_path)
        self.status_bar.showMessage(f"Archivo descargado y cargado: {os.path.basename(file_path)}")
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if os.path.isfile(file_path):
                self._load_input_file(file_path)
    
    def closeEvent(self, event):
        self._stop_audio()
        self._save_settings()
        
        if self.processor_thread and self.processor_thread.isRunning():
            self.processor_thread.cancel()
            self.processor_thread.terminate()
            self.processor_thread.wait()
        
        event.accept()
