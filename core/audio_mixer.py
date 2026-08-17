import os
import numpy as np
from PySide6.QtCore import QObject, Signal
import tempfile
import soundfile as sf


class AudioMixer(QObject):
    mix_progress = Signal(int)
    mix_finished = Signal(str)
    mix_error = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.stems = {}
        self.sample_rate = 44100
    
    def set_stems(self, stems, sample_rate=44100):
        self.stems = stems
        self.sample_rate = sample_rate
    
    def mix_stems(self, volumes, output_path):
        if not self.stems:
            self.mix_error.emit("No hay stems para mezclar")
            return None
        
        try:
            mixed = None
            max_length = 0
            
            for stem_name, stem_data in self.stems.items():
                if len(stem_data) > max_length:
                    max_length = len(stem_data)
            
            mixed = np.zeros(max_length, dtype=np.float32)
            
            total_stems = len(self.stems)
            for i, (stem_name, stem_data) in enumerate(self.stems.items()):
                volume = volumes.get(stem_name, 100) / 100.0
                
                if volume > 0:
                    padded = np.zeros(max_length, dtype=np.float32)
                    padded[:len(stem_data)] = stem_data
                    mixed += padded * volume
                
                self.mix_progress.emit(int((i / total_stems) * 80))
            
            max_val = np.max(np.abs(mixed))
            if max_val > 1.0:
                mixed = mixed / max_val * 0.95
            
            self.mix_progress.emit(90)
            
            sf.write(output_path, mixed, self.sample_rate)
            
            self.mix_progress.emit(100)
            self.mix_finished.emit(output_path)
            
            return output_path
            
        except Exception as e:
            self.mix_error.emit(str(e))
            return None
    
    def preview_stem(self, stem_name):
        if stem_name in self.stems:
            temp_path = tempfile.mktemp(suffix=".wav")
            sf.write(temp_path, self.stems[stem_name], self.sample_rate)
            return temp_path
        return None
