import re
import nltk
from typing import List, Dict, Any
from arabic_reshaper import reshape
from bidi.algorithm import get_display

class TextFormatter:
    def __init__(self):
        # قوائم المصطلحات العلمية الشائعة (يمكن توسيعها)
        self.scientific_terms = {
            'math': ['integral', 'derivative', 'equation', 'theorem', 'proof', 'algebra', 'calculus'],
            'physics': ['velocity', 'acceleration', 'quantum', 'relativity', 'force', 'energy'],
            'chemistry': ['molecule', 'compound', 'reaction', 'element', 'bond', 'organic'],
            'biology': ['cell', 'dna', 'rna', 'protein', 'enzyme', 'metabolism'],
            'cs': ['algorithm', 'programming', 'software', 'hardware', 'database', 'network']
        }
        
        # قواعد التنسيق للغات المختلفة
        self.formatting_rules = {
            'ar': {
                'sentence_endings': ['.', '؟', '!'],
                'paragraph_min_length': 50,
                'max_sentence_length': 200
            },
            'en': {
                'sentence_endings': ['.', '?', '!'],
                'paragraph_min_length': 100,
                'max_sentence_length': 250
            }
        }
    
    def format_transcription(self, text: str, language: str = 'auto') -> Dict[str, Any]:
    
    #   تنسيق النص المحول بشكل ذكي
    
        if language == 'auto':
            language = self._detect_language(text)
        
        # تنظيف النص الأساسي
        cleaned_text = self._clean_text(text, language)
        
        # إضافة علامات الترقيم الذكية
        punctuated_text = self._add_smart_punctuation(cleaned_text, language)
        
        # تقسيم النص إلى فقرات
        paragraphs = self._split_into_paragraphs(punctuated_text, language)
        
        # تصحيح المصطلحات العلمية
        formatted_paragraphs = []
        for paragraph in paragraphs:
            formatted_paragraph = self._correct_scientific_terms(paragraph, language)
            formatted_paragraphs.append(formatted_paragraph)
        
        # إعادة تجميع النص
        formatted_text = '\\n\\n'.join(formatted_paragraphs)
        
        return {
            'original_text': text,
            'formatted_text': formatted_text,
            'language': language,
            'paragraphs': formatted_paragraphs,
            'paragraph_count': len(formatted_paragraphs),
            'formatting_applied': ['cleaning', 'punctuation', 'paragraph_splitting', 'term_correction']
        }
    
    def _detect_language(self, text: str) -> str:
    
    #   كشف اللغة من النص (تبسيطي)

        arabic_chars = len(re.findall(r'[\\u0600-\\u06FF]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        if arabic_chars > english_chars:
            return 'ar'
        else:
            return 'en'
    
    def _clean_text(self, text: str, language: str) -> str:
    
    #   تنظيف النص من الأخطاء الشائعة

        # إزالة المسافات الزائدة
        text = re.sub(r'\\s+', ' ', text)
        
        # إزالة المسافات قبل علامات الترقيم
        text = re.sub(r'\\s+([.,!?;:])', r'\\1', text)
        
        # إضافة مسافة بعد علامات الترقيم (إذا لم تكن موجودة)
        text = re.sub(r'([.,!?;:])(?!\\s|$)', r'\\1 ', text)
        
        # معالجة النص العربي
        if language == 'ar':
            text = self._reshape_arabic_text(text)
        
        return text.strip()
    
    def _reshape_arabic_text(self, text: str) -> str:

    #   إعادة تشكيل النص العربي للتنسيص الصحيح

        try:
            reshaped_text = reshape(text)
            displayed_text = get_display(reshaped_text)
            return displayed_text
        except:
            return text
    
    def _add_smart_punctuation(self, text: str, language: str) -> str:
    
    #   إضافة علامات ترقيم ذكية بناءً على قواعد اللغة
    
        if language == 'ar':
            # إضافة النقاط في نهاية الجمل العربية
            sentences = re.split(r'([.!؟])', text)
            formatted_sentences = []
            
            for i in range(0, len(sentences)-1, 2):
                sentence = sentences[i].strip()
                punctuation = sentences[i+1] if i+1 < len(sentences) else ''
                
                if sentence and not sentence.endswith(('.', '!', '؟')):
                    sentence += '.'
                
                formatted_sentences.append(sentence + punctuation)
            
            text = ' '.join(formatted_sentences)
        
        elif language == 'en':
            # إضافة النقاط في نهاية الجمل الإنجليزية
            sentences = re.split(r'([.!?])', text)
            formatted_sentences = []
            
            for i in range(0, len(sentences)-1, 2):
                sentence = sentences[i].strip()
                punctuation = sentences[i+1] if i+1 < len(sentences) else ''
                
                if sentence and not sentence.endswith(('.', '!', '?')):
                    sentence += '.'
                
                formatted_sentences.append(sentence + punctuation)
            
            text = ' '.join(formatted_sentences)
        
        return text
    
    def _split_into_paragraphs(self, text: str, language: str) -> List[str]:

    #   تقسيم النص إلى فقرات ذكية
    
        rules = self.formatting_rules.get(language, self.formatting_rules['en'])
        min_length = rules['paragraph_min_length']
        max_sentence_length = rules['max_sentence_length']
        
        # تقسيم إلى جمل أولاً
        if language == 'ar':
            sentences = re.split(r'[.!؟]\\s*', text)
        else:
            sentences = re.split(r'[.!?]\\s*', text)
        
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # تجميع الجمل في فقرات
        paragraphs = []
        current_paragraph = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # إذا كانت الجملة طويلة جداً، يمكن تقسيمها
            if sentence_length > max_sentence_length:
                if current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
                    current_length = 0
                
                # تقسيم الجملة الطويلة
                parts = self._split_long_sentence(sentence, language)
                for part in parts:
                    if current_length + len(part) > min_length and current_paragraph:
                        paragraphs.append(' '.join(current_paragraph))
                        current_paragraph = [part]
                        current_length = len(part)
                    else:
                        current_paragraph.append(part)
                        current_length += len(part)
            else:
                if current_length + sentence_length > min_length and current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = [sentence]
                    current_length = sentence_length
                else:
                    current_paragraph.append(sentence)
                    current_length += sentence_length
        
        if current_paragraph:
            paragraphs.append(' '.join(current_paragraph))
        
        return paragraphs
    
    def _split_long_sentence(self, sentence: str, language: str) -> List[str]:
        
    #   تقسيم الجمل الطويلة إلى جمل أقصر
        
        if language == 'ar':
            # تقسيم باستخدام الروابط العربية
            connectors = ['و', 'ف', 'ثم', 'أو', 'إما', 'لكن', 'بل', 'حتى', 'إذن']
            pattern = '|'.join([f'\\s{conn}\\s' for conn in connectors])
        else:
            # تقسيم باستخدام الروابط الإنجليزية
            connectors = ['and', 'but', 'or', 'however', 'therefore', 'moreover', 'furthermore']
            pattern = '|'.join([f'\\s{conn}\\s' for conn in connectors])
        
        parts = re.split(pattern, sentence)
        return [part.strip() for part in parts if part.strip()]
    
    def _correct_scientific_terms(self, text: str, language: str) -> str:

    #   تصحيح المصطلحات العلمية الشائعة

        # هذه وظيفة أساسية، يمكن تطويرها باستخدام قواعد أكثر تعقيداً أو نموذج ذكي
        corrections = {
            'ar': {
                'رياضيات': 'رياضيات',
                'فيزياء': 'فيزياء',
                'كيمياء': 'كيمياء',
                'أحياء': 'أحياء',
                'حاسوب': 'حاسوب'
            },
            'en': {
                'mathmatic': 'mathematics',
                'phyics': 'physics',
                'chemisty': 'chemistry',
                'biolgy': 'biology',
                'compter': 'computer'
            }
        }
        
        lang_corrections = corrections.get(language, {})
        for wrong, correct in lang_corrections.items():
            text = text.replace(wrong, correct)
        
        return text
    
    def format_with_timestamps(self, segments: List[Dict]) -> List[Dict]:
        
    #   تنسيق النص مع الطوابع الزمنية
    
        formatted_segments = []
        
        for segment in segments:
            if 'text' in segment:
                formatted_text = self.format_transcription(segment['text'])
                
                formatted_segment = {
                    'start': segment.get('start', 0),
                    'end': segment.get('end', 0),
                    'text': segment['text'],
                    'formatted_text': formatted_text['formatted_text'],
                    'confidence': segment.get('confidence', 0)
                }
                
                formatted_segments.append(formatted_segment)
        
        return formatted_segments

text_formatter = TextFormatter()