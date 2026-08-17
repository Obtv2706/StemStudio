from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox, QLineEdit, QPushButton, QGroupBox
from PySide6.QtCore import Qt
from config import EXPORT_FORMATS, MP3_BITRATES, STEM_DISPLAY_NAMES
from core.exporter import sanitize_filename


class ExportDialog(QDialog):
    def __init__(self, stem_names, current_volumes, input_base_name="", mix_name="", parent=None):
        super().__init__(parent)
        self.stem_names = stem_names
        self.current_volumes = current_volumes
        self.input_base_name = input_base_name
        self.mix_name = mix_name
        self.setWindowTitle("Exportar Mezcla")
        self.setMinimumWidth(450)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        name_group = QGroupBox("Nombre del archivo")
        name_layout = QHBoxLayout(name_group)
        self.name_input = QLineEdit()
        self.name_input.setText(self._get_default_name())
        name_layout.addWidget(self.name_input)
        layout.addWidget(name_group)
        
        format_group = QGroupBox("Formato de salida")
        format_layout = QVBoxLayout(format_group)
        
        format_row = QHBoxLayout()
        format_label = QLabel("Formato:")
        self.format_combo = QComboBox()
        self.format_combo.addItems(list(EXPORT_FORMATS.keys()))
        self.format_combo.currentTextChanged.connect(self._on_format_changed)
        format_row.addWidget(format_label)
        format_row.addWidget(self.format_combo)
        format_row.addStretch()
        format_layout.addLayout(format_row)
        
        quality_row = QHBoxLayout()
        quality_label = QLabel("Calidad:")
        self.quality_combo = QComboBox()
        self.quality_combo.addItems([f"{b} kbps" for b in MP3_BITRATES])
        quality_row.addWidget(quality_label)
        quality_row.addWidget(self.quality_combo)
        quality_row.addStretch()
        format_layout.addLayout(quality_row)
        self.quality_row_widget = quality_row
        
        self.quality_label = quality_label
        self.quality_combo_widget = self.quality_combo
        
        layout.addWidget(format_group)
        
        stems_group = QGroupBox("Stems a incluir")
        stems_layout = QVBoxLayout(stems_group)
        
        self.stem_checkboxes = {}
        for stem_name in self.stem_names:
            row = QHBoxLayout()
            
            display_name = STEM_DISPLAY_NAMES.get(stem_name, stem_name.title())
            checkbox = QCheckBox(display_name)
            checkbox.setChecked(self.current_volumes.get(stem_name, 100) > 0)
            
            volume = self.current_volumes.get(stem_name, 100)
            vol_label = QLabel(f"({volume}%)")
            vol_label.setStyleSheet("color: #7A818A;")
            
            row.addWidget(checkbox)
            row.addWidget(vol_label)
            row.addStretch()
            
            stems_layout.addLayout(row)
            self.stem_checkboxes[stem_name] = checkbox
        
        layout.addWidget(stems_group)
        
        buttons = QHBoxLayout()
        buttons.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(cancel_btn)
        
        export_btn = QPushButton("📤 Exportar")
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #5B8FA8;
                color: #0F1215;
                font-weight: bold;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #6FA3BC;
            }
        """)
        export_btn.clicked.connect(self.accept)
        buttons.addWidget(export_btn)
        
        layout.addLayout(buttons)
        
        self._on_format_changed(self.format_combo.currentText())
    
    def _get_default_name(self):
        base = sanitize_filename(self.input_base_name) if self.input_base_name else "export"
        mix = sanitize_filename(self.mix_name) if self.mix_name else "Mezcla"
        
        if mix and mix != "Mezcla":
            return f"{base}_{mix}"
        
        return f"{base}_{mix}"
    
    def _on_format_changed(self, format_name):
        is_wav = format_name == "WAV"
        self.quality_label.setVisible(not is_wav)
        self.quality_combo_widget.setVisible(not is_wav)
    
    def get_export_settings(self):
        selected_stems = [name for name, checkbox in self.stem_checkboxes.items() if checkbox.isChecked()]
        
        quality_text = self.quality_combo_widget.currentText()
        quality = quality_text.split()[0] if quality_text else "320"
        
        return {
            "format": self.format_combo.currentText(),
            "quality": quality,
            "filename": self.name_input.text(),
            "stems": selected_stems
        }
