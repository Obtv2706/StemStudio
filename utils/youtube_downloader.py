import os
import json
import glob
from datetime import datetime
from PySide6.QtCore import QObject, Signal, QThread


class YouTubeDownloader(QObject):
    progress = Signal(int, str)
    finished = Signal(str, str)
    error = Signal(str)
    
    def __init__(self, download_dir, history_file):
        super().__init__()
        self.download_dir = download_dir
        self.history_file = history_file
        self._cancel_flag = False
    
    def download(self, url):
        self._cancel_flag = False
        
        try:
            import yt_dlp
        except ImportError:
            self.error.emit("yt-dlp no esta instalado. Ejecuta: pip install yt-dlp")
            return
        
        os.makedirs(self.download_dir, exist_ok=True)
        
        self.progress.emit(0, "Obteniendo info del video...")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.download_dir, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'paths': {'home': self.download_dir},
            'quiet': True,
            'no_warnings': True,
            'progress_hooks': [self._progress_hook],
            'extractor_args': {'youtube': {'player_client': ['android', 'web', 'ios']}},
        }
        
        attempts = [
            ydl_opts,
            dict(ydl_opts, extractor_args={}),
            dict(ydl_opts, http_headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}),
        ]
        
        last_error = None
        
        for attempt in attempts:
            if self._cancel_flag:
                return
            
            try:
                with yt_dlp.YoutubeDL(attempt) as ydl:
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', 'video')
                    self.progress.emit(10, f"Descargando: {title}")
                    
                    ydl.download([url])
                    
                    filepath = self._find_downloaded_file()
                    
                    if not filepath:
                        self.error.emit("No se encontro el archivo descargado.")
                        return
                    
                    self._add_to_history(title, filepath, url)
                    self.finished.emit(filepath, title)
                    return
                    
            except Exception as e:
                last_error = str(e)
        
        if last_error:
            self.error.emit(last_error)
    
    def _progress_hook(self, d):
        if self._cancel_flag:
            raise Exception("Descarga cancelada")
        
        if d.get('status') == 'downloading':
            percent = d.get('_percent_str', '0%').strip()
            try:
                pct = int(float(percent.replace('%', '')))
                self.progress.emit(pct, f"Descargando... {percent}")
            except:
                self.progress.emit(0, f"Descargando... {percent}")
        elif d.get('status') == 'finished':
            self.progress.emit(100, "Convirtiendo a MP3...")
    
    def _find_downloaded_file(self):
        mp3_files = glob.glob(os.path.join(self.download_dir, '*.mp3'))
        
        if not mp3_files:
            return None
        
        newest = max(mp3_files, key=os.path.getmtime)
        return newest
    
    def cancel(self):
        self._cancel_flag = True
    
    def _add_to_history(self, title, filepath, url):
        history = self._load_history()
        
        entry = {
            "title": title,
            "filepath": filepath,
            "url": url,
            "date": datetime.now().isoformat()
        }
        
        history.insert(0, entry)
        history = history[:50]
        
        os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    
    def _load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    def get_history(self):
        return self._load_history()


class YouTubeDownloadThread(QThread):
    progress = Signal(int, str)
    finished = Signal(str, str)
    error = Signal(str)
    
    def __init__(self, url, download_dir, history_file):
        super().__init__()
        self.url = url
        self.downloader = YouTubeDownloader(download_dir, history_file)
        self.downloader.progress.connect(self.progress.emit)
        self.downloader.finished.connect(self.finished.emit)
        self.downloader.error.connect(self.error.emit)
    
    def run(self):
        self.downloader.download(self.url)
    
    def cancel(self):
        self.downloader.cancel()
