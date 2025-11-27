import numpy as np
import librosa
import soundfile as sf
import os
import noisereduce as nr

class NoiseReduction:
    def __init__(self):
        self.supported = True
    
    def reduce_noise(self, input_path: str, output_path: str):
  
        # تقليل ضوضاء الخلفية من الملف الصوتي
   
        try:
            # Load audio file
            audio, sr = librosa.load(input_path, sr=16000)
            
            # Apply noise reduction
            reduced_noise = nr.reduce_noise(
                y=audio,
                sr=sr,
                prop_decrease=0.75,  # Reduce 75% of noise
                stationary=True
            )
            
            # Save processed audio
            sf.write(output_path, reduced_noise, sr)
            
            # Verify output
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True
            return False
            
        except Exception as e:
            print(f"Noise reduction error: {e}")
            # Fallback: copy original file
            import shutil
            shutil.copy2(input_path, output_path)
            return True

noise_reducer = NoiseReduction()