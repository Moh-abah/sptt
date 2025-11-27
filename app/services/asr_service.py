import whisper
import os
import torch
from typing import Dict, Any, List
from app.config import settings


class ASRService:
    def __init__(self):
        self.model = None
        self.model_loaded = False

        self.available_languages = {
            'ar': 'arabic', 'en': 'english', 'fr': 'french', 'de': 'german',
            'es': 'spanish', 'it': 'italian', 'pt': 'portuguese', 'ru': 'russian',
            'zh': 'chinese', 'ja': 'japanese', 'ko': 'korean', 'hi': 'hindi'
        }

    
    def load_model(self):
        """
        تحميل نموذج Whisper
        """
        try:
            # Check if model is already loaded
            if self.model_loaded and self.model is not None:
                return True
                
            print(f"Loading Whisper model: {settings.model_size}")
            self.model = whisper.load_model(
                settings.model_size, 
                download_root=settings.model_path,
                device="cuda" if torch.cuda.is_available() else "cpu"
            )
            self.model_loaded = True
            print("Whisper model loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    


    def detect_language(self, audio_path: str) -> Dict[str, Any]:

        # كشف اللغة تلقائياً من الملف الصوتي
  
        if not self.model_loaded:
            if not self.load_model():
                raise Exception("Failed to load ASR model")
        
        try:
            # Load audio and pad/trim it to fit 30 seconds
            audio = whisper.load_audio(audio_path)
            audio = whisper.pad_or_trim(audio)
            
            # Make log-Mel spectrogram and move to the same device as the model
            mel = whisper.log_mel_spectrogram(audio).to(self.model.device)
            
            # Detect the spoken language
            _, probs = self.model.detect_language(mel)
            detected_lang = max(probs, key=probs.get)
            
            return {
                'language': detected_lang,
                'language_name': self.available_languages.get(detected_lang, 'unknown'),
                'confidence': float(probs[detected_lang]),
                'all_probs': {lang: float(prob) for lang, prob in probs.items()}
            }
        except Exception as e:
            raise Exception(f"Language detection failed: {str(e)}")





    def transcribe_audio(self, audio_path: str, language: str = "auto", task: str = "transcribe") -> Dict[str, Any]:

        # تحويل الصوت إلى نص مع خيارات متقدمة
  
        if not self.model_loaded:
            if not self.load_model():
                raise Exception("Failed to load ASR model")
        
        try:
            # Set language options
            if language == "auto":
                lang_result = self.detect_language(audio_path)
                language = lang_result['language']
                print(f"Detected language: {language} ({lang_result['language_name']}) with confidence {lang_result['confidence']:.2f}")
            
            # Transcribe audio
            options = {
                'language': language if language != "auto" else None,
                'task': task,
                'fp16': torch.cuda.is_available(),  # Use FP16 if GPU available
                'verbose': False
            }
            
            result = self.model.transcribe(audio_path, **options)
            
            # Enhance result with additional metadata
            enhanced_result = {
                'text': result['text'].strip(),
                'language': language,
                'language_name': self.available_languages.get(language, 'unknown'),
                'segments': result.get('segments', []),
                'duration': result.get('duration', 0),
                'confidence': self._calculate_confidence(result.get('segments', [])),
                'word_timestamps': self._extract_word_timestamps(result.get('segments', []))
            }
            
            return enhanced_result
            
        except Exception as e:
            raise Exception(f"Transcription failed: {str(e)}")
    
    def _calculate_confidence(self, segments: List[Dict]) -> float:

        # حساب متوسط الثقة من المقاطع

        if not segments:
            return 0.0
        
        confidences = [segment.get('confidence', 0) for segment in segments]
        return sum(confidences) / len(confidences)
    
    def _extract_word_timestamps(self, segments: List[Dict]) -> List[Dict]:
 
        # استخراج الطوابع الزمنية للكلمات

        word_timestamps = []
        for segment in segments:
            words = segment.get('words', [])
            for word in words:
                word_timestamps.append({
                    'word': word.get('word', ''),
                    'start': word.get('start', 0),
                    'end': word.get('end', 0),
                    'confidence': word.get('confidence', 0)
                })
        return word_timestamps
    
    def get_supported_languages(self) -> Dict[str, str]:

        # الحصول على اللغات المدعومة

        return self.available_languages















asr_service = ASRService()