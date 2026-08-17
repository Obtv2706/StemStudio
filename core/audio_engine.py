import os
from PySide6.QtCore import QObject, Signal, QUrl, QTimer
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput


class AudioEngine(QObject):
    position_changed = Signal(int)
    duration_changed = Signal(int)
    state_changed = Signal(str)
    playback_finished = Signal()
    
    def __init__(self):
        super().__init__()
        self.players = {}
        self.audio_outputs = {}
        self.current_file = None
        self.duration = 0
        self.position = 0
        self.is_playing = False
        self._position_timer = QTimer()
        self._position_timer.timeout.connect(self._update_position)
        self._position_timer.setInterval(50)
        
    def load_file(self, file_path):
        self.stop()
        self.unload_all()
        
        self.current_file = file_path
        
        player = QMediaPlayer()
        audio_output = QAudioOutput()
        player.setAudioOutput(audio_output)
        player.setSource(QUrl.fromLocalFile(file_path))
        
        self.players["master"] = player
        self.audio_outputs["master"] = audio_output
        
        player.durationChanged.connect(self._on_duration_changed)
        player.mediaStatusChanged.connect(self._on_media_status_changed)
        player.positionChanged.connect(self._on_position_changed)
        
    def load_stems(self, stem_files):
        self.stop()
        self.unload_all()
        
        for stem_name, file_path in stem_files.items():
            if os.path.exists(file_path):
                player = QMediaPlayer()
                audio_output = QAudioOutput()
                player.setAudioOutput(audio_output)
                player.setSource(QUrl.fromLocalFile(file_path))
                
                self.players[stem_name] = player
                self.audio_outputs[stem_name] = audio_output
        
        if self.players:
            first_player = list(self.players.values())[0]
            first_player.durationChanged.connect(self._on_duration_changed)
            first_player.mediaStatusChanged.connect(self._on_media_status_changed)
            first_player.positionChanged.connect(self._on_position_changed)
    
    def unload_all(self):
        for player in self.players.values():
            player.stop()
        self.players.clear()
        self.audio_outputs.clear()
        self.duration = 0
        self.position = 0
    
    def play(self):
        if not self.players:
            return
        
        for player in self.players.values():
            player.play()
        
        self.is_playing = True
        self._position_timer.start()
        self.state_changed.emit("playing")
    
    def pause(self):
        if not self.players:
            return
        
        for player in self.players.values():
            player.pause()
        
        self.is_playing = False
        self._position_timer.stop()
        self.state_changed.emit("paused")
    
    def stop(self):
        if not self.players:
            return
        
        for player in self.players.values():
            player.stop()
        
        self.is_playing = False
        self._position_timer.stop()
        self.position = 0
        self.position_changed.emit(0)
        self.state_changed.emit("stopped")
    
    def seek(self, position_ms):
        if not self.players:
            return
        
        for player in self.players.values():
            player.setPosition(position_ms)
        
        self.position = position_ms
        self.position_changed.emit(position_ms)
    
    def set_volume(self, stem_name, volume):
        if stem_name in self.audio_outputs:
            self.audio_outputs[stem_name].setVolume(volume / 100.0)
    
    def set_master_volume(self, volume):
        for audio_output in self.audio_outputs.values():
            audio_output.setVolume(volume / 100.0)
    
    def mute_stem(self, stem_name, muted):
        if stem_name in self.audio_outputs:
            if muted:
                self.audio_outputs[stem_name].setVolume(0)
            else:
                pass
    
    def get_position(self):
        return self.position
    
    def get_duration(self):
        return self.duration
    
    def is_ready(self):
        return len(self.players) > 0
    
    def _on_duration_changed(self, duration):
        self.duration = duration
        self.duration_changed.emit(duration)
    
    def _on_position_changed(self, position):
        self.position = position
        self.position_changed.emit(position)
    
    def _on_media_status_changed(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.is_playing = False
            self._position_timer.stop()
            self.playback_finished.emit()
            self.state_changed.emit("finished")
    
    def _update_position(self):
        if self.players and self.is_playing:
            first_player = list(self.players.values())[0]
            self.position = first_player.position()
            self.position_changed.emit(self.position)
