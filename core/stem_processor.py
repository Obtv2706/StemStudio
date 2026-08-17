import os
import sys
import io
import traceback
from PySide6.QtCore import QObject, Signal, QThread
import numpy as np


class StemProcessor(QObject):
    progress_changed = Signal(int, str)
    processing_finished = Signal(bool, str, dict)
    processing_error = Signal(str)
    
    def __init__(self):
        super().__init__()
        self._cancel_flag = False
        self._processing = False
        
    def process(self, input_file, output_folder, model="htdemucs_ft", device="auto"):
        if self._processing:
            return
        
        self._processing = True
        self._cancel_flag = False
        
        try:
            self.progress_changed.emit(0, "Iniciando procesamiento...")
            
            result = self._run_demucs(input_file, output_folder, model, device)
            
            if self._cancel_flag:
                self.progress_changed.emit(0, "Procesamiento cancelado")
                self.processing_finished.emit(False, "Cancelado por el usuario", {})
            elif result["success"]:
                self.progress_changed.emit(100, "Procesamiento completado")
                self.processing_finished.emit(True, "", result)
            else:
                self.processing_error.emit(result["error"])
                
        except Exception as e:
            self.processing_error.emit(str(e))
        finally:
            self._processing = False
    
    def _run_demucs(self, input_file, output_folder, model, device):
        import sys
        import io
        
        try:
            self.progress_changed.emit(5, "Cargando Demucs...")
            from demucs.api import Separator
            import tqdm
            tqdm.disable = True
        except Exception as e:
            return {"success": False, "error": f"No se pudo importar Demucs: {e}", "stems": {}}
        
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        
        try:
            self.progress_changed.emit(10, f"Cargando modelo {model}...")
            
            device_arg = None if device == "auto" else device
            separator = Separator(model=model, device=device_arg, progress=True)
            
            self.progress_changed.emit(20, "Separando audio...")
            
            origin, separated = separator.separate_audio_file(input_file)
            
            if self._cancel_flag:
                return {"success": False, "error": "Cancelado", "stems": {}}
            
            self.progress_changed.emit(60, "Guardando stems...")
            
            track_name = os.path.splitext(os.path.basename(input_file))[0]
            model_output_dir = os.path.join(output_folder, model, track_name)
            os.makedirs(model_output_dir, exist_ok=True)
            
            stems = {}
            stem_files = {}
            
            total_stems = len(separated)
            for i, (stem_name, stem_tensor) in enumerate(separated.items()):
                if self._cancel_flag:
                    return {"success": False, "error": "Cancelado", "stems": {}}
                
                progress = 60 + int((i / total_stems) * 35)
                self.progress_changed.emit(progress, f"Guardando {stem_name}...")
                
                stem_path = os.path.join(model_output_dir, f"{stem_name}.wav")
                
                import soundfile as sf
                stem_numpy = stem_tensor.numpy().T
                sf.write(stem_path, stem_numpy, separator.samplerate)
                
                stems[stem_name] = stem_numpy
                stem_files[stem_name] = stem_path
            
            self.progress_changed.emit(95, "Finalizando...")
            
            return {
                "success": True,
                "error": "",
                "stems": stems,
                "stem_files": stem_files,
                "output_dir": model_output_dir,
                "sample_rate": separator.samplerate
            }
            
        except Exception as e:
            return {"success": False, "error": f"{traceback.format_exc()}", "stems": {}}
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr
    
    def cancel(self):
        self._cancel_flag = True
    
    def is_processing(self):
        return self._processing


class StemProcessorThread(QThread):
    progress_changed = Signal(int, str)
    processing_finished = Signal(bool, str, dict)
    processing_error = Signal(str)
    
    def __init__(self, input_file, output_folder, model="htdemucs_ft", device="auto"):
        super().__init__()
        self.input_file = input_file
        self.output_folder = output_folder
        self.model = model
        self.device = device
        self._processor = StemProcessor()
        
        self._processor.progress_changed.connect(self.progress_changed.emit)
        self._processor.processing_finished.connect(self.processing_finished.emit)
        self._processor.processing_error.connect(self.processing_error.emit)
    
    def run(self):
        self._processor.process(self.input_file, self.output_folder, self.model, self.device)
    
    def cancel(self):
        self._processor.cancel()
