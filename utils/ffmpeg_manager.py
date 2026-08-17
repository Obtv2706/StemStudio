import os
import sys
import zipfile
import requests
from io import BytesIO
from config import FFMPEG_DOWNLOAD_URL, FFMPEG_DIR


class FFmpegManager:
    def __init__(self):
        self.ffmpeg_exe = None
        self.ffprobe_exe = None
        
    def get_ffmpeg_path(self):
        if self.ffmpeg_exe and os.path.exists(self.ffmpeg_exe):
            return self.ffmpeg_exe
        
        bundled_path = os.path.join(FFMPEG_DIR, "ffmpeg.exe")
        if os.path.exists(bundled_path):
            self.ffmpeg_exe = bundled_path
            return bundled_path
        
        system_ffmpeg = self._find_system_ffmpeg()
        if system_ffmpeg:
            self.ffmpeg_exe = system_ffmpeg
            return system_ffmpeg
        
        return None
    
    def get_ffprobe_path(self):
        if self.ffprobe_exe and os.path.exists(self.ffprobe_exe):
            return self.ffprobe_exe
        
        bundled_path = os.path.join(FFMPEG_DIR, "ffprobe.exe")
        if os.path.exists(bundled_path):
            self.ffprobe_exe = bundled_path
            return bundled_path
        
        return None
    
    def _find_system_ffmpeg(self):
        paths = os.environ.get("PATH", "").split(os.pathsep)
        for path in paths:
            exe = os.path.join(path, "ffmpeg.exe")
            if os.path.exists(exe):
                return exe
        return None
    
    def is_available(self):
        return self.get_ffmpeg_path() is not None
    
    def download_ffmpeg(self, progress_callback=None):
        if self.is_available():
            return True
        
        try:
            if progress_callback:
                progress_callback(0, "Descargando FFmpeg...")
            
            response = requests.get(FFMPEG_DOWNLOAD_URL, stream=True, timeout=30)
            total_size = int(response.headers.get('content-length', 0))
            
            downloaded = 0
            chunks = []
            
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    chunks.append(chunk)
                    downloaded += len(chunk)
                    if total_size > 0 and progress_callback:
                        percent = int((downloaded / total_size) * 50)
                        progress_callback(percent, f"Descargando FFmpeg... {percent}%")
            
            if progress_callback:
                progress_callback(50, "Extrayendo FFmpeg...")
            
            zip_data = BytesIO(b''.join(chunks))
            
            os.makedirs(FFMPEG_DIR, exist_ok=True)
            
            with zipfile.ZipFile(zip_data, 'r') as zf:
                members = zf.namelist()
                total_members = len(members)
                
                for i, member in enumerate(members):
                    if member.endswith('/'):
                        continue
                    
                    filename = os.path.basename(member)
                    if filename in ('ffmpeg.exe', 'ffprobe.exe'):
                        source = zf.open(member)
                        target = os.path.join(FFMPEG_DIR, filename)
                        with open(target, 'wb') as f:
                            f.write(source.read())
                    
                    if progress_callback:
                        percent = 50 + int((i / total_members) * 50)
                        progress_callback(percent, f"Extrayendo FFmpeg... {percent}%")
            
            if progress_callback:
                progress_callback(100, "FFmpeg instalado correctamente")
            
            return True
            
        except Exception as e:
            if progress_callback:
                progress_callback(-1, f"Error descargando FFmpeg: {str(e)}")
            return False
    
    def ensure_ffmpeg(self, progress_callback=None):
        if self.is_available():
            return True
        
        return self.download_ffmpeg(progress_callback)
