import os

APP_NAME = "Stem Studio"
APP_VERSION = "2.0.0"

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 800
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 600

SUPPORTED_AUDIO_FORMATS = [
    "WAV (*.wav)",
    "MP3 (*.mp3)",
    "FLAC (*.flac)",
    "M4A (*.m4a)",
    "OGG (*.ogg)",
    "AAC (*.aac)",
    "WMA (*.wma)",
    "Todos los archivos (*.*)"
]

STEM_COLORS = {
    "vocals": "#5B8FA8",
    "drums": "#A85B5B",
    "bass": "#8B6B9B",
    "piano": "#B89050",
    "guitar": "#5B9B6F",
    "other": "#7A818A"
}

STEM_NAMES_4 = ["vocals", "drums", "bass", "other"]
STEM_NAMES_6 = ["vocals", "drums", "bass", "piano", "guitar", "other"]

STEM_DISPLAY_NAMES = {
    "vocals": "Vocals",
    "drums": "Drums",
    "bass": "Bass",
    "piano": "Piano",
    "guitar": "Guitar",
    "other": "Other"
}

DEMUCS_MODELS = {
    "htdemucs_ft": {
        "name": "htdemucs_ft",
        "display": "htdemucs_ft (Rapido, 4 stems)",
        "stems": 4,
        "description": "Modelo rapido, buena calidad"
    },
    "htdemucs": {
        "name": "htdemucs",
        "display": "htdemucs (Mejor calidad, 4 stems)",
        "stems": 4,
        "description": "Mejor calidad, mas lento"
    },
    "mdx_extra": {
        "name": "mdx_extra",
        "display": "mdx_extra (Excelente calidad, 4 stems)",
        "stems": 4,
        "description": "Excelente calidad, mas lento"
    },
    "mdx_extra_q": {
        "name": "mdx_extra_q",
        "display": "mdx_extra_q (Muy rapido, 4 stems)",
        "stems": 4,
        "description": "Version cuantizada, muy rapido"
    },
    "htdemucs_6s": {
        "name": "htdemucs_6s",
        "display": "htdemucs_6s (6 stems)",
        "stems": 6,
        "description": "Separacion en 6 stems"
    }
}

DEFAULT_MODEL = "htdemucs"

PRESETS = {
    "Instrumental": {
        "vocals": 0, "drums": 100, "bass": 100, "piano": 100, "guitar": 100, "other": 100
    },
    "A capella": {
        "vocals": 100, "drums": 0, "bass": 0, "piano": 0, "guitar": 0, "other": 0
    },
    "Drums Only": {
        "vocals": 0, "drums": 100, "bass": 0, "piano": 0, "guitar": 0, "other": 0
    },
    "Bass Boost": {
        "vocals": 0, "drums": 70, "bass": 100, "piano": 50, "guitar": 50, "other": 50
    },
    "Vocals + Bass": {
        "vocals": 100, "drums": 0, "bass": 100, "piano": 0, "guitar": 0, "other": 0
    },
    "Full Mix": {
        "vocals": 100, "drums": 100, "bass": 100, "piano": 100, "guitar": 100, "other": 100
    }
}

EXPORT_FORMATS = {
    "WAV": {"ext": "wav", "codec": "pcm_s16le", "requires_ffmpeg": False},
    "MP3": {"ext": "mp3", "codec": "libmp3lame", "requires_ffmpeg": True},
    "FLAC": {"ext": "flac", "codec": "flac", "requires_ffmpeg": True},
    "M4A": {"ext": "m4a", "codec": "aac", "requires_ffmpeg": True},
    "OGG": {"ext": "ogg", "codec": "libvorbis", "requires_ffmpeg": True}
}

MP3_BITRATES = ["320", "256", "192", "128"]

HISTORY_FILE = "data/history.json"
MAX_HISTORY_FILES = 10

FFMPEG_DOWNLOAD_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
FFMPEG_DIR = "resources/ffmpeg"

YOUTUBE_DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Music", "StemStudio")
YOUTUBE_HISTORY_FILE = "data/youtube_history.json"
