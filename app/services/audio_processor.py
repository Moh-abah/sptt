import ffmpeg
import os
import shutil
from pydub import AudioSegment
import numpy as np

class AudioProcessor:
    @staticmethod
    def convert_to_wav(input_path: str, output_path: str):
        try:
            # Get file extension
            file_ext = os.path.splitext(input_path)[1].lower()
            
            if file_ext == '.wav':
                # If already WAV, just check and convert if needed
                audio = AudioSegment.from_wav(input_path)
                if audio.frame_rate != 16000 or audio.channels != 1:
                    audio = audio.set_frame_rate(16000).set_channels(1)
                    audio.export(output_path, format='wav')
                else:
                    # Copy file if already in correct format
                    shutil.copy2(input_path, output_path)
            else:
                # Use ffmpeg to convert audio to 16kHz mono WAV
                (
                    ffmpeg
                    .input(input_path)
                    .output(output_path, ar=16000, ac=1, format='wav')
                    .run(quiet=True, overwrite_output=True)
                )
            
            # Verify conversion
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True
            return False
        except Exception as e:
            print(f"Audio conversion error: {e}")
            return False
    
    @staticmethod
    def get_audio_duration(file_path: str):
        """
        الحصول على مدة الملف الصوتي
        """
        try:
            audio = AudioSegment.from_file(file_path)
            return len(audio) / 1000  # Return duration in seconds
        except Exception as e:
            print(f"Error getting audio duration: {e}")
            return 0
    
    @staticmethod
    def get_audio_info(file_path: str):
        """
        الحصول على معلومات مفصلة عن الملف الصوتي
        """
        try:
            audio = AudioSegment.from_file(file_path)
            return {
                "duration_seconds": len(audio) / 1000,
                "sample_rate": audio.frame_rate,
                "channels": audio.channels,
                "bit_depth": audio.sample_width * 8,
                "file_size_mb": os.path.getsize(file_path) / (1024 * 1024)
            }
        except Exception as e:
            print(f"Error getting audio info: {e}")
            return {}
    
    @staticmethod
    def normalize_audio(input_path: str, output_path: str):
        """
        تطبيع مستوى الصوت
        """
        try:
            (
                ffmpeg
                .input(input_path)
                .filter('loudnorm')
                .output(output_path)
                .run(quiet=True, overwrite_output=True)
            )
            return True
        except Exception as e:
            print(f"Audio normalization error: {e}")
            return False

audio_processor = AudioProcessor()
