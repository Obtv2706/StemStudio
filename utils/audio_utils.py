import os
import numpy as np


def get_audio_duration(file_path):
    try:
        import soundfile as sf
        info = sf.info(file_path)
        return info.duration
    except:
        pass
    
    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000.0
    except:
        pass
    
    return None


def load_audio_samples(file_path, sample_rate=44100):
    try:
        import soundfile as sf
        data, sr = sf.read(file_path)
        
        if sr != sample_rate:
            import librosa
            data = librosa.resample(data, orig_sr=sr, target_sr=sample_rate)
        
        if len(data.shape) > 1:
            data = data.mean(axis=1)
        
        return data, sample_rate
    except:
        return None, None


def calculate_waveform(audio_data, samples=1000):
    if audio_data is None or len(audio_data) == 0:
        return np.zeros(samples)
    
    chunk_size = len(audio_data) // samples
    if chunk_size < 1:
        chunk_size = 1
    
    waveform = np.zeros(samples)
    
    for i in range(samples):
        start = i * chunk_size
        end = min(start + chunk_size, len(audio_data))
        if start < len(audio_data):
            chunk = audio_data[start:end]
            waveform[i] = np.max(np.abs(chunk))
    
    return waveform


def normalize_audio(audio_data):
    if audio_data is None:
        return None
    
    max_val = np.max(np.abs(audio_data))
    if max_val > 0:
        return audio_data / max_val
    return audio_data


def calculate_rms(audio_data, window_size=1024):
    if audio_data is None:
        return []
    
    rms_values = []
    for i in range(0, len(audio_data), window_size):
        window = audio_data[i:i + window_size]
        rms = np.sqrt(np.mean(window ** 2))
        rms_values.append(rms)
    
    return rms_values
