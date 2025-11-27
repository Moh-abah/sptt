import langdetect
from langdetect import DetectorFactory
from typing import Dict, Any

# Ensure consistent results
DetectorFactory.seed = 0

class LanguageDetector:
    def __init__(self):
        self.supported_languages = {
            'ar': 'Arabic', 'en': 'English', 'fr': 'French', 'de': 'German',
            'es': 'Spanish', 'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian',
            'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean', 'hi': 'Hindi'
        }
    
    def detect_from_text(self, text: str) -> Dict[str, Any]:

        # كشف اللغة من النص
 
        try:
            if len(text.strip()) < 10:
                return {'language': 'unknown', 'confidence': 0.0}
            
            # Use langdetect for text-based language detection
            probabilities = langdetect.detect_langs(text)
            best_lang = probabilities[0]
            
            return {
                'language': best_lang.lang,
                'language_name': self.supported_languages.get(best_lang.lang, 'unknown'),
                'confidence': best_lang.prob,
                'all_probs': {lang.lang: lang.prob for lang in probabilities}
            }
        except Exception as e:
            return {'language': 'unknown', 'confidence': 0.0, 'error': str(e)}

language_detector = LanguageDetector()