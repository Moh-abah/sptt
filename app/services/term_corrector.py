import re
from typing import Dict, List, Tuple

class TermCorrector:
    def __init__(self):
        # قاموس المصطلحات العلمية متعددة اللغات
        self.scientific_terms = {
            'ar': {
                'رياضيات': [
                    'تكامل', 'تفاضل', 'معادلة', 'نظرية', 'برهان', 'جبر', 'حساب', 'إحصاء', 
                    'احتمالات', 'مصفوفة', 'متجه', 'حد', 'متسلسلة', 'لوغاريتم', 'دالة', 'منحنى'
                ],
                'فيزياء': [
                    'سرعة', 'تسارع', 'كم', 'نسبية', 'قوة', 'طاقة', 'كتلة', 'ضغط', 'موجة', 
                    'كهرومغناطيسية', 'جاذبية', 'حركة', 'زخم', 'اهتزاز', 'مغناطيسية'
                ],
                'كيمياء': [
                    'جزيء', 'مركب', 'تفاعل', 'عنصر', 'رابطة', 'عضوي', 'غير عضوي', 'حمض', 
                    'قاعدة', 'ذرة', 'إلكترون', 'بروتون', 'نواة', 'محلول', 'تركيز'
                ],
                'أحياء': [
                    'خلية', 'حمض نووي', 'بروتين', 'إنزيم', 'استقلاب', 'جين', 'كروموسوم', 
                    'مناعة', 'بكتيريا', 'فيروس', 'نسيج', 'عضو', 'أيض', 'هيموغلوبين'
                ],
                'هندسة': [
                    'محرك', 'دائرة', 'جهد', 'تيار', 'إشارة', 'نظام', 'مقاومة', 'مكثف', 
                    'حساس', 'تحكم', 'روبوت', 'هيدروليك', 'ميكانيكا', 'إنشاءات', 'مواد'
                ],
                'طب': [
                    'تشخيص', 'جراحة', 'أعصاب', 'عضلة', 'عظم', 'مرض', 'علاج', 'فحص', 
                    'أشعة', 'مناعة', 'دواء', 'أورام', 'فيروس', 'ميكروب', 'تحاليل'
                ],
                'حاسوب': [
                    'خوارزمية', 'بيانات', 'شبكة', 'برمجة', 'ذكاء اصطناعي', 'تعلم آلي', 
                    'متغير', 'دالة', 'صفوف', 'قواعد بيانات', 'خادم', 'عميل', 'تشفير', 'نظام تشغيل'
                ]
            },
            'en': {
                'mathematics': [
                    'integral', 'derivative', 'equation', 'theorem', 'proof', 'algebra', 
                    'calculus', 'statistics', 'probability', 'matrix', 'vector', 'limit', 
                    'series', 'logarithm', 'function', 'curve'
                ],
                'physics': [
                    'velocity', 'acceleration', 'quantum', 'relativity', 'force', 'energy', 
                    'mass', 'pressure', 'wave', 'electromagnetism', 'gravity', 'motion', 
                    'momentum', 'vibration', 'magnetism'
                ],
                'chemistry': [
                    'molecule', 'compound', 'reaction', 'element', 'bond', 'organic', 
                    'inorganic', 'acid', 'base', 'atom', 'electron', 'proton', 'nucleus', 
                    'solution', 'concentration'
                ],
                'biology': [
                    'cell', 'dna', 'protein', 'enzyme', 'metabolism', 'gene', 'chromosome', 
                    'immunity', 'bacteria', 'virus', 'tissue', 'organ', 'hemoglobin', 'rna', 'metabolism'
                ],
                'engineering': [
                    'engine', 'circuit', 'voltage', 'current', 'signal', 'system', 
                    'resistor', 'capacitor', 'sensor', 'control', 'robot', 'hydraulic', 
                    'mechanics', 'construction', 'materials'
                ],
                'medicine': [
                    'diagnosis', 'surgery', 'nerve', 'muscle', 'bone', 'disease', 'treatment', 
                    'scan', 'radiology', 'immunity', 'drug', 'tumor', 'virus', 'microbe', 'analysis'
                ],
                'computer_science': [
                    'algorithm', 'data', 'network', 'programming', 'artificial intelligence', 
                    'machine learning', 'variable', 'function', 'arrays', 'database', 
                    'server', 'client', 'encryption', 'operating system'
                ]
            }
        }

        
        # أنماط الأخطاء الشائعة
        self.common_errors = {
            'ar': {
                'الهمزات': {
                    'ء': ['ئ', 'ؤ', 'أ', 'إ'],
                    'أ': ['ا', 'إ'],
                    'إ': ['ا', 'أ']
                },
                'التنقيط': {
                    'ت': ['ة'],
                    'ة': ['ت']
                }
            },
            'en': {
                'double_letters': ['mm', 'nn', 'pp', 'tt', 'rr', 'ss'],
                'vowel_errors': {
                    'e': ['i', 'a'],
                    'i': ['e', 'a'],
                    'a': ['e', 'i']
                }
            }
        }
    
    def correct_text(self, text: str, language: str = 'auto') -> Dict[str, any]:
        # \"\"\"
        # تصحيح النص مع التركيز على المصطلحات العلمية
        # \"\"\"
        if language == 'auto':
            language = self._detect_language(text)
        
        # تصحيح الأخطاء الإملائية الشائعة
        corrected_text = self._correct_common_errors(text, language)
        
        # تحسين المصطلحات العلمية
        enhanced_text = self._enhance_scientific_terms(corrected_text, language)
        
        # التحقق من التنسيق
        final_text = self._format_scientific_content(enhanced_text, language)
        
        return {
            'original_text': text,
            'corrected_text': corrected_text,
            'enhanced_text': final_text,
            'language': language,
            'corrections_applied': ['common_errors', 'scientific_terms', 'formatting']
        }
    
    def _detect_language(self, text: str) -> str:
        # \"\"\"
        # كشف اللغة من النص
        # \"\"\"
        arabic_chars = len(re.findall(r'[\\u0600-\\u06FF]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        if arabic_chars > english_chars:
            return 'ar'
        else:
            return 'en'
    
    def _correct_common_errors(self, text: str, language: str) -> str:
        # \"\"\"
        # تصحيح الأخطاء الشائعة
        # \"\"\"
        if language == 'ar':
            # تصحيح الهمزات
            text = re.sub(r'[ئؤ]', 'ء', text)
            text = re.sub(r'\\bا\\b', 'أ', text)  # في بداية الكلمة
            
            # تصحيح التنقيط
            text = re.sub(r'\\bة\\b', 'ت', text)  # في بعض السياقات
            
        elif language == 'en':
            # تصحيح الأخطاء الشائعة في الإنجليزية
            corrections = {
                'recieve': 'receive',
                'seperate': 'separate',
                'definately': 'definitely',
                'occured': 'occurred',
                'adress': 'address'
            }
            
            for wrong, correct in corrections.items():
                text = re.sub(r'\\b' + wrong + r'\\b', correct, text, flags=re.IGNORECASE)
        
        return text
    
    def _enhance_scientific_terms(self, text: str, language: str) -> str:
        # \"\"\"
        # تحسين وتمييز المصطلحات العلمية
        # \"\"\"
        terms_dict = self.scientific_terms.get(language, {})
        
        for category, terms in terms_dict.items():
            for term in terms:
                # البحث عن المصطلح مع احتمالية وجود أخطاء طفيفة
                pattern = self._create_fuzzy_pattern(term, language)
                text = re.sub(pattern, term, text, flags=re.IGNORECASE)
        
        return text
    
    def _create_fuzzy_pattern(self, term: str, language: str) -> str:
        # \"\"\"
        # إنشاء نمط مطابقة ضبابي للمصطلحات
        # \"\"\"
        if language == 'ar':
            # للعربية، نبحث مع مراعاة الهمزات والتنقيط
            fuzzy_term = term
            # إضافة بدائل للهمزات
            fuzzy_term = fuzzy_term.replace('أ', '[أإا]')
            fuzzy_term = fuzzy_term.replace('إ', '[أإا]')
            return fuzzy_term
        else:
            # للإنجليزية، نسمح ببعض الأخطاء الإملائية
            fuzzy_term = ''
            for char in term:
                if char in self.common_errors['en']['vowel_errors']:
                    alternatives = self.common_errors['en']['vowel_errors'][char] + [char]
                    fuzzy_term += '[' + ''.join(alternatives) + ']'
                else:
                    fuzzy_term += char
            return fuzzy_term
    
    def _format_scientific_content(self, text: str, language: str) -> str:
        # \"\"\"
        # تنسيق المحتوى العلمي
        # \"\"\"
        # تمييز المعادلات الرياضية
        if language == 'ar':
            text = re.sub(r'(\\d+\\s*[+\\-*/=]\\s*\\d+)', r'«\\1»', text)
        else:
            text = re.sub(r'(\\d+\\s*[+\\-*/=]\\s*\\d+)', r'"\\1"', text)
        
        # تمييز الرموز العلمية
        scientific_symbols = ['α', 'β', 'γ', 'δ', 'Δ', 'σ', 'μ', 'λ', 'π']
        for symbol in scientific_symbols:
            if symbol in text:
                text = text.replace(symbol, f'**{symbol}**')
        
        return text
    
    def extract_scientific_terms(self, text: str, language: str = 'auto') -> List[Dict]:

        # استخراج المصطلحات العلمية من النص
 
        if language == 'auto':
            language = self._detect_language(text)
        
        extracted_terms = []
        terms_dict = self.scientific_terms.get(language, {})
        
        for category, terms in terms_dict.items():
            for term in terms:
                if term.lower() in text.lower():
                    extracted_terms.append({
                        'term': term,
                        'category': category,
                        'language': language,
                        'positions': [m.start() for m in re.finditer(re.escape(term), text, re.IGNORECASE)]
                    })
        
        return extracted_terms

term_corrector = TermCorrector()