import os
import re
import subprocess
import tempfile
import soundfile as sf
import numpy as np
from PySide6.QtCore import QObject, Signal
from config import EXPORT_FORMATS, MP3_BITRATES


def sanitize_filename(name):
    name = name.strip()
    name = re.sub(r'[\\/:*?"<>|]', '_', name)
    name = name.replace(' ', '_')
    name = re.sub(r'_+', '_', name)
    name = name.strip('_')
    return name


class Exporter(QObject):
    export_progress = Signal(int, str)
    export_finished = Signal(str)
    export_error = Signal(str)
    
    def __init__(self, ffmpeg_manager=None):
        super().__init__()
        self.ffmpeg_manager = ffmpeg_manager
    
    def export_mix(self, stems, volumes, sample_rate, output_path, format="WAV", bitrate="320"):
        self.export_progress.emit(0, "Preparando exportación...")
        
        try:
            mixed = self._mix_stems(stems, volumes, sample_rate)
            
            if mixed is None:
                self.export_error.emit("Error al mezclar stems")
                return None
            
            self.export_progress.emit(50, "Guardando archivo...")
            
            format_info = EXPORT_FORMATS.get(format, EXPORT_FORMATS["WAV"])
            
            if format == "WAV":
                sf.write(output_path, mixed, sample_rate)
            else:
                if self.ffmpeg_manager and not self.ffmpeg_manager.is_available():
                    self.export_progress.emit(55, "Verificando FFmpeg...")
                    if not self.ffmpeg_manager.ensure_ffmpeg():
                        self.export_error.emit("FFmpeg no está disponible")
                        return None
                
                temp_wav = tempfile.mktemp(suffix=".wav")
                sf.write(temp_wav, mixed, sample_rate)
                
                self.export_progress.emit(70, f"Convirtiendo a {format}...")
                
                result = self._convert_with_ffmpeg(temp_wav, output_path, format, bitrate)
                
                if os.path.exists(temp_wav):
                    os.remove(temp_wav)
                
                if not result:
                    self.export_error.emit(f"Error al convertir a {format}")
                    return None
            
            self.export_progress.emit(100, "Exportación completada")
            self.export_finished.emit(output_path)
            
            return output_path
            
        except Exception as e:
            self.export_error.emit(str(e))
            return None
    
    def export_stems(self, stems, sample_rate, output_dir, format="WAV", bitrate="320"):
        total = len(stems)
        exported = {}
        
        for i, (stem_name, stem_data) in enumerate(stems.items()):
            self.export_progress.emit(int((i / total) * 100), f"Exportando {stem_name}...")
            
            base_name = stem_name
            ext = EXPORT_FORMATS.get(format, EXPORT_FORMATS["WAV"])["ext"]
            output_path = os.path.join(output_dir, f"{base_name}.{ext}")
            
            if format == "WAV":
                sf.write(output_path, stem_data, sample_rate)
            else:
                temp_wav = tempfile.mktemp(suffix=".wav")
                sf.write(temp_wav, stem_data, sample_rate)
                
                if self._convert_with_ffmpeg(temp_wav, output_path, format, bitrate):
                    if os.path.exists(temp_wav):
                        os.remove(temp_wav)
                else:
                    if os.path.exists(temp_wav):
                        os.remove(temp_wav)
                    continue
            
            exported[stem_name] = output_path
        
        self.export_progress.emit(100, "Exportación completada")
        self.export_finished.emit(output_dir)
        
        return exported
    
    def _mix_stems(self, stems, volumes, sample_rate):
        if not stems:
            return None
        
        first = list(stems.values())[0]
        is_multichannel = getattr(first, "ndim", 1) == 2
        
        max_length = max(len(s) for s in stems.values())
        channels = first.shape[1] if is_multichannel else 1
        
        if is_multichannel:
            mixed = np.zeros((max_length, channels), dtype=np.float32)
        else:
            mixed = np.zeros(max_length, dtype=np.float32)
        
        for stem_name, stem_data in stems.items():
            volume = volumes.get(stem_name, 100) / 100.0
            
            if volume > 0:
                padded = np.zeros_like(mixed)
                padded[:len(stem_data)] = stem_data
                mixed += padded * volume
        
        max_val = np.max(np.abs(mixed))
        if max_val > 1.0:
            mixed = mixed / max_val * 0.95
        
        return mixed
    
    def _convert_with_ffmpeg(self, input_path, output_path, format, bitrate="320"):
        if not self.ffmpeg_manager:
            return False
        
        ffmpeg_exe = self.ffmpeg_manager.get_ffmpeg_path()
        if not ffmpeg_exe:
            return False
        
        format_info = EXPORT_FORMATS.get(format, EXPORT_FORMATS["WAV"])
        codec = format_info.get("codec", "pcm_s16le")
        
        cmd = [
            ffmpeg_exe,
            "-y",
            "-i", input_path,
        ]
        
        if format == "MP3":
            cmd.extend(["-codec:a", "libmp3lame", "-b:a", f"{bitrate}k"])
        elif format == "FLAC":
            cmd.extend(["-codec:a", "flac"])
        elif format == "M4A":
            cmd.extend(["-codec:a", "aac", "-b:a", f"{bitrate}k"])
        elif format == "OGG":
            cmd.extend(["-codec:a", "libvorbis", "-b:a", f"{bitrate}k"])
        
        cmd.append(output_path)
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            process.communicate()
            
            return process.returncode == 0
        except:
            return False
