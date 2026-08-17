from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QComboBox, QPushButton, QInputDialog
from PySide6.QtCore import Signal
from config import PRESETS


class PresetSelector(QWidget):
    preset_selected = Signal(str, dict)
    preset_saved = Signal(str, dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.custom_presets = {}
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        preset_label = QLabel("Preset:")
        preset_label.setStyleSheet("color: #D0D4D8; font-weight: bold;")
        layout.addWidget(preset_label)
        
        self.preset_combo = QComboBox()
        self.preset_combo.setMinimumWidth(150)
        self.preset_combo.currentTextChanged.connect(self._on_preset_changed)
        layout.addWidget(self.preset_combo)
        
        self.save_btn = QPushButton("💾")
        self.save_btn.setToolTip("Guardar preset actual")
        self.save_btn.setFixedSize(32, 32)
        self.save_btn.clicked.connect(self._save_preset)
        layout.addWidget(self.save_btn)
        
        self._load_presets()
    
    def _load_presets(self):
        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()
        self.preset_combo.addItem("Personalizado")
        
        for preset_name in PRESETS.keys():
            self.preset_combo.addItem(preset_name)
        
        for preset_name in self.custom_presets.keys():
            self.preset_combo.addItem(f"★ {preset_name}")
        
        self.preset_combo.blockSignals(False)
    
    def _on_preset_changed(self, preset_name):
        if preset_name == "Personalizado":
            return
        
        if preset_name.startswith("★ "):
            preset_name = preset_name[2:]
            volumes = self.custom_presets.get(preset_name, {})
        else:
            volumes = PRESETS.get(preset_name, {})
        
        if volumes:
            self.preset_selected.emit(preset_name, volumes)
    
    def _save_preset(self):
        name, ok = QInputDialog.getText(self, "Guardar Preset", "Nombre del preset:")
        
        if ok and name:
            self.custom_presets[name] = {}
            self.preset_saved.emit(name, {})
            self._load_presets()
            self.preset_combo.setCurrentText(f"★ {name}")
    
    def set_current_volumes(self, volumes):
        if self.preset_combo.currentText() == "Personalizado":
            return
    
    def add_custom_preset(self, name, volumes):
        self.custom_presets[name] = volumes
        self._load_presets()
    
    def load_custom_presets(self, presets):
        self.custom_presets = presets or {}
        self._load_presets()
