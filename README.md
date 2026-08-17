# Stem Studio

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![Platform](https://img.shields.io/badge/platform-Windows%20x64-lightgrey)
![License](https://img.shields.io/badge/license-MIT-yellow)

Separador de stems de audio impulsado por inteligencia artificial. Aísla vocals, drums, bass, piano, guitar y other de cualquier archivo de audio.

## Características

- **Separación por IA** con modelos Demucs (htdemucs, htdemucs_ft, mdx_extra)
- **4 o 6 stems** según el modelo seleccionado
- **Reproductor integrado** con visualización de onda de audio
- **Mezclador de stems** con controles de volumen, mute y solo por pista
- **Exportación** a múltiples formatos (WAV, FLAC, MP3)
- **YouTube** - descarga y separa audio directamente desde URLs
- **Presets personalizables** - guarda y carga configuraciones de mezcla
- **Interfaz oscura** minimalista

## Instalación

### Opción 1: Instalador (recomendado)

1. Descarga `StemStudioSetup.exe` desde [Releases](https://github.com/Obtv2706/StemStudio/releases)
2. Ejecuta el instalador
3. La app se instala en `%LOCALAPPDATA%\Programs\Stem Studio`
4. Opcionalmente crea accesos directos en el escritorio y menú inicio

### Opción 2: Ejecutar desde código fuente

```bash
# Clonar el repositorio
git clone https://github.com/Obtv2706/StemStudio.git
cd StemStudio

# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # Linux/macOS

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python app.py
```

## Requisitos del sistema

| Componente | Mínimo |
|---|---|
| SO | Windows 10 (x64) |
| Python | 3.11+ (solo si ejecutas desde código fuente) |
| RAM | 4 GB (8 GB recomendado) |
| Disco | 2 GB para dependencias + espacio para stems de salida |
| GPU | Opcional (acelera el procesamiento si hay CUDA compatible) |

## Modelos de separación

| Modelo | Stems | Velocidad | Calidad |
|---|---|---|---|
| `htdemucs_ft` | 4 | Rápido | Buena |
| `htdemucs` | 4 | Medio | Mejor |
| `mdx_extra` | 4 | Lento | Excelente |
| `mdx_extra_q` | 4 | Muy rápido | Muy buena |
| `htdemucs_6s` | 6 | Medio | Buena |

> Los modelos se descargan automáticamente (~1-3 GB) la primera vez que se procesa audio.

## Formatos soportados

**Entrada:** WAV, MP3, FLAC, M4A, OGG, AAC, WMA
**Salida:** WAV, FLAC, MP3

## Estructura del proyecto

```
StemStudio/
├── app.py                  # Punto de entrada
├── config.py               # Configuración general
├── requirements.txt        # Dependencias Python
├── core/
│   ├── audio_engine.py     # Motor de audio y reproducción
│   ├── audio_mixer.py      # Mezcla de stems
│   ├── exporter.py         # Exportación a múltiples formatos
│   └── stem_processor.py   # Procesamiento IA (Demucs)
├── ui/
│   ├── main_window.py      # Ventana principal
│   ├── styles/
│   │   └── dark_theme.qss  # Tema oscuro
│   └── widgets/
│       ├── waveform_widget.py
│       ├── player_controls.py
│       ├── stem_mixer.py
│       ├── youtube_widget.py
│       ├── export_dialog.py
│       └── preset_selector.py
├── utils/
│   └── audio_utils.py      # Utilidades de audio
├── assets/
│   └── app.ico             # Icono de la aplicación
├── build.bat               # Script de compilación (PyInstaller)
└── installer.iss           # Script del instalador (Inno Setup)
```

## Compilar el instalador

```bash
# Compilar el ejecutable con PyInstaller
build.bat

# Compilar el instalador con Inno Setup
"C:\Program Files\GitHub CLI\..\..\Users\...\ISCC.exe" installer.iss
```

## Licencia

MIT
