from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QSlider
from PySide6.QtCore import Qt, Signal
from config import STEM_COLORS, STEM_DISPLAY_NAMES


class StemMixer(QWidget):
    volumes_changed = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stem_controls = {}
        self.stems_loaded = False
        self._setup_ui()
    
    def _setup_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(10, 10, 10, 10)
        self.layout.setSpacing(8)
        
        self.no_stems_label = QLabel("No hay stems cargados. Procesa un archivo de audio primero.")
        self.no_stems_label.setAlignment(Qt.AlignCenter)
        self.no_stems_label.setStyleSheet("color: #7A818A; font-style: italic;")
        self.layout.addWidget(self.no_stems_label)
        
        self.stems_container = QWidget()
        self.stems_layout = QVBoxLayout(self.stems_container)
        self.stems_layout.setContentsMargins(0, 0, 0, 0)
        self.stems_layout.setSpacing(6)
        self.stems_container.hide()
        self.layout.addWidget(self.stems_container)
        
        self.layout.addStretch()
    
    def set_stems(self, stem_names):
        for control in self.stem_controls.values():
            control['widget'].deleteLater()
        self.stem_controls.clear()
        
        while self.stems_layout.count():
            item = self.stems_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if not stem_names:
            self.no_stems_label.show()
            self.stems_container.hide()
            self.stems_loaded = False
            return
        
        self.no_stems_label.hide()
        self.stems_container.show()
        self.stems_loaded = True
        
        for stem_name in stem_names:
            control_widget = self._create_stem_control(stem_name)
            self.stems_layout.addWidget(control_widget)
            
            self.stem_controls[stem_name] = {
                'widget': control_widget,
                'slider': control_widget.findChild(QSlider, f"slider_{stem_name}"),
                'mute_btn': control_widget.findChild(QPushButton, f"mute_{stem_name}"),
                'solo_btn': control_widget.findChild(QPushButton, f"solo_{stem_name}"),
                'preview_btn': control_widget.findChild(QPushButton, f"preview_{stem_name}"),
                'volume_label': control_widget.findChild(QLabel, f"vol_{stem_name}"),
                'muted': False,
                'soloed': False
            }
    
    def _create_stem_control(self, stem_name):
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: #161B20;
                border-radius: 6px;
                padding: 4px;
            }}
        """)
        
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)
        
        color = STEM_COLORS.get(stem_name, "#D0D4D8")
        display_name = STEM_DISPLAY_NAMES.get(stem_name, stem_name.title())
        
        icon_label = QLabel()
        icon_label.setText(self._get_stem_icon(stem_name))
        icon_label.setStyleSheet(f"font-size: 18px; color: {color};")
        icon_label.setFixedWidth(24)
        layout.addWidget(icon_label)
        
        name_label = QLabel(display_name)
        name_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 12px;")
        name_label.setFixedWidth(70)
        layout.addWidget(name_label)
        
        slider = QSlider(Qt.Horizontal)
        slider.setObjectName(f"slider_{stem_name}")
        slider.setRange(0, 100)
        slider.setValue(100)
        slider.setFixedHeight(20)
        slider.valueChanged.connect(lambda v, s=stem_name: self._on_volume_changed(s, v))
        layout.addWidget(slider, 1)
        
        volume_label = QLabel("100%")
        volume_label.setObjectName(f"vol_{stem_name}")
        volume_label.setStyleSheet("color: #7A818A; font-size: 10px;")
        volume_label.setFixedWidth(40)
        volume_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(volume_label)
        
        mute_btn = QPushButton("M")
        mute_btn.setObjectName(f"mute_{stem_name}")
        mute_btn.setFixedSize(28, 28)
        mute_btn.setCheckable(True)
        mute_btn.setToolTip("Mute")
        mute_btn.setStyleSheet("""
            QPushButton {
                background-color: #252C33;
                color: #D0D4D8;
                border-radius: 4px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #2A3038;
            }
            QPushButton:checked {
                background-color: #A85B5B;
                color: #D0D4D8;
            }
        """)
        mute_btn.clicked.connect(lambda checked, s=stem_name: self._on_mute_clicked(s, checked))
        layout.addWidget(mute_btn)
        
        solo_btn = QPushButton("S")
        solo_btn.setObjectName(f"solo_{stem_name}")
        solo_btn.setFixedSize(28, 28)
        solo_btn.setCheckable(True)
        solo_btn.setToolTip("Solo")
        solo_btn.setStyleSheet("""
            QPushButton {
                background-color: #252C33;
                color: #D0D4D8;
                border-radius: 4px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #2A3038;
            }
            QPushButton:checked {
                background-color: #5B8FA8;
                color: #0F1215;
            }
        """)
        solo_btn.clicked.connect(lambda checked, s=stem_name: self._on_solo_clicked(s, checked))
        layout.addWidget(solo_btn)
        
        return widget
    
    def _get_stem_icon(self, stem_name):
        icons = {
            "vocals": "🎤",
            "drums": "🥁",
            "bass": "🎸",
            "piano": "🎹",
            "guitar": "🎸",
            "other": "🎵"
        }
        return icons.get(stem_name, "🎵")
    
    def _on_volume_changed(self, stem_name, value):
        if stem_name in self.stem_controls:
            control = self.stem_controls[stem_name]
            control['volume_label'].setText(f"{value}%")
            
            self._emit_volumes()
    
    def _on_mute_clicked(self, stem_name, checked):
        if stem_name in self.stem_controls:
            self.stem_controls[stem_name]['muted'] = checked
            self._emit_volumes()
    
    def _on_solo_clicked(self, stem_name, checked):
        if stem_name in self.stem_controls:
            self.stem_controls[stem_name]['soloed'] = checked
            self._emit_volumes()
    
    def _emit_volumes(self):
        volumes = self.get_volumes()
        self.volumes_changed.emit(volumes)
    
    def get_volumes(self):
        volumes = {}
        
        solo_active = any(c['soloed'] for c in self.stem_controls.values())
        
        for stem_name, control in self.stem_controls.items():
            if control['muted']:
                volumes[stem_name] = 0
            elif solo_active:
                if control['soloed']:
                    volumes[stem_name] = control['slider'].value()
                else:
                    volumes[stem_name] = 0
            else:
                volumes[stem_name] = control['slider'].value()
        
        return volumes
    
    def set_volumes(self, volumes):
        for stem_name, volume in volumes.items():
            if stem_name in self.stem_controls:
                control = self.stem_controls[stem_name]
                control['slider'].blockSignals(True)
                control['slider'].setValue(volume)
                control['volume_label'].setText(f"{volume}%")
                control['slider'].blockSignals(False)
    
    def reset_volumes(self):
        for control in self.stem_controls.values():
            control['slider'].blockSignals(True)
            control['slider'].setValue(100)
            control['mute_btn'].setChecked(False)
            control['solo_btn'].setChecked(False)
            control['volume_label'].setText("100%")
            control['muted'] = False
            control['soloed'] = False
            control['slider'].blockSignals(False)
