import os
import json
from typing import Dict, Any, Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_RIGHT, TA_LEFT, TA_CENTER
from reportlab.lib.colors import black, darkblue, darkgreen
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from arabic_reshaper import reshape
from bidi.algorithm import get_display
from app.config import settings


class DocumentGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._register_fonts()
    
    def _register_fonts(self):
        """
        تسجيل الخطوط العربية والإنجليزية
        """
        try:
            # تسجيل الخط العربي (سيتم البحث عنه في النظام أو تنزيله)
            arabic_font_paths = [
                '/usr/share/fonts/truetype/arabic/arial.ttf',
                '/app/fonts/arabic.ttf',
                './fonts/arabic.ttf'
            ]
            
            for font_path in arabic_font_paths:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont('Arabic', font_path))
                    break
            
            # الخط الإنجليزي الافتراضي
            pdfmetrics.registerFont(TTFont('English', 'Helvetica'))
            
        except Exception as e:
            print(f"Warning: Could not register custom fonts: {e}")
    
    def generate_pdf(self, data: Dict[str, Any], output_path: str) -> Dict[str, Any]:
        """
        إنشاء مستند PDF من النص المنسق
        """
        try:
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )
            
            story = []
            language = data.get('language', 'en')
            
            # إضافة عنوان المستند
            title_style = self._create_title_style(language)
            title_text = f"نص المحاضرة - {data.get('filename', 'غير معروف')}" if language == 'ar' else f"Lecture Transcript - {data.get('filename', 'Unknown')}"
            title = Paragraph(title_text, title_style)
            story.append(title)
            story.append(Spacer(1, 20))
            
            # إضافة معلومات الملف
            info_style = self._create_info_style(language)
            info_text = self._format_document_info(data, language)
            info_paragraph = Paragraph(info_text, info_style)
            story.append(info_paragraph)
            story.append(Spacer(1, 15))
            
            # إضافة النص المنسق
            content_style = self._create_content_style(language)
            formatted_text = data.get('corrected_text') or data.get('formatted_text') or data.get('text', '')
            
            if language == 'ar':
                formatted_text = self._reshape_arabic_text(formatted_text)
            
            # تقسيم النص إلى فقرات
            paragraphs = formatted_text.split('\n\n')
            
            for i, paragraph in enumerate(paragraphs):
                if paragraph.strip():
                    # إضافة عنوان للفقرات الكبيرة
                    if len(paragraph) > 200 and language == 'ar':
                        p_title = f"الفقرة {i+1}"
                    elif len(paragraph) > 200:
                        p_title = f"Paragraph {i+1}"
                    else:
                        p_title = None
                    
                    if p_title:
                        title_p = Paragraph(p_title, self._create_subtitle_style(language))
                        story.append(title_p)
                        story.append(Spacer(1, 5))
                    
                    content_p = Paragraph(paragraph, content_style)
                    story.append(content_p)
                    story.append(Spacer(1, 12))
            
            # بناء المستند
            doc.build(story)
            
            return {
                'success': True,
                'output_path': output_path,
                'format': 'pdf',
                'page_size': 'A4',
                'paragraph_count': len([p for p in paragraphs if p.strip()])
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'format': 'pdf'
            }
    
    def generate_docx(self, data: Dict[str, Any], output_path: str) -> Dict[str, Any]:
        """
        إنشاء مستند DOCX من النص المنسق
        """
        try:
            doc = Document()
            language = data.get('language', 'en')
            
            # إضافة العنوان
            title = doc.add_heading(level=1)
            title_text = f"نص المحاضرة - {data.get('filename', 'غير معروف')}" if language == 'ar' else f"Lecture Transcript - {data.get('filename', 'Unknown')}"
            title_run = title.add_run(title_text)
            title_run.font.size = Pt(16)
            title_run.bold = True
            title.alignment = WD_ALIGN_PARAGRAPH.RIGHT if language == 'ar' else WD_ALIGN_PARAGRAPH.LEFT
            
            # إضافة معلومات المستند
            doc.add_paragraph()  # سطر فارغ
            
            info_paragraph = doc.add_paragraph()
            info_text = self._format_document_info(data, language)
            info_run = info_paragraph.add_run(info_text)
            info_run.font.size = Pt(10)
            info_run.italic = True
            info_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT if language == 'ar' else WD_ALIGN_PARAGRAPH.LEFT
            
            doc.add_paragraph()  # سطر فارغ
            
            # إضافة النص المنسق
            formatted_text = data.get('corrected_text') or data.get('formatted_text') or data.get('text', '')
            paragraphs = formatted_text.split('\n\n')
            
            for i, paragraph in enumerate(paragraphs):
                if paragraph.strip():
                    # إضافة فقرة جديدة
                    p = doc.add_paragraph()
                    
                    # إضافة عنوان للفقرات الكبيرة
                    if len(paragraph) > 200:
                        if language == 'ar':
                            title_run = p.add_run(f"الفقرة {i+1}:\n")
                        else:
                            title_run = p.add_run(f"Paragraph {i+1}:\n")
                        title_run.bold = True
                        title_run.font.size = Pt(11)
                    
                    # إضافة النص الرئيسي
                    content_run = p.add_run(paragraph)
                    content_run.font.size = Pt(11)
                    
                    # ضبط المحاذاة
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if language == 'ar' else WD_ALIGN_PARAGRAPH.LEFT
                    
                    # إضافة تباعد
                    p.paragraph_format.space_after = Pt(8)
            
            # حفظ المستند
            doc.save(output_path)
            
            return {
                'success': True,
                'output_path': output_path,
                'format': 'docx',
                'paragraph_count': len([p for p in paragraphs if p.strip()])
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'format': 'docx'
            }
    
    def _create_title_style(self, language: str) -> ParagraphStyle:
        """
        إنشاء نمط العنوان بناءً على اللغة
        """
        if language == 'ar':
            return ParagraphStyle(
                'ArabicTitle',
                parent=self.styles['Heading1'],
                fontName='Arabic',
                fontSize=16,
                textColor=darkblue,
                spaceAfter=30,
                alignment=TA_RIGHT
            )
        else:
            return ParagraphStyle(
                'EnglishTitle',
                parent=self.styles['Heading1'],
                fontName='English',
                fontSize=16,
                textColor=darkblue,
                spaceAfter=30,
                alignment=TA_LEFT
            )
    
    def _create_subtitle_style(self, language: str) -> ParagraphStyle:
        """
        إنشاء نمط العناوين الفرعية
        """
        if language == 'ar':
            return ParagraphStyle(
                'ArabicSubtitle',
                parent=self.styles['Heading2'],
                fontName='Arabic',
                fontSize=12,
                textColor=darkgreen,
                spaceAfter=12,
                alignment=TA_RIGHT
            )
        else:
            return ParagraphStyle(
                'EnglishSubtitle',
                parent=self.styles['Heading2'],
                fontName='English',
                fontSize=12,
                textColor=darkgreen,
                spaceAfter=12,
                alignment=TA_LEFT
            )
    
    def _create_info_style(self, language: str) -> ParagraphStyle:
        """
        إنشاء نمط معلومات المستند
        """
        if language == 'ar':
            return ParagraphStyle(
                'ArabicInfo',
                parent=self.styles['Normal'],
                fontName='Arabic',
                fontSize=9,
                textColor=black,
                spaceAfter=12,
                alignment=TA_RIGHT
            )
        else:
            return ParagraphStyle(
                'EnglishInfo',
                parent=self.styles['Normal'],
                fontName='English',
                fontSize=9,
                textColor=black,
                spaceAfter=12,
                alignment=TA_LEFT
            )
    
    def _create_content_style(self, language: str) -> ParagraphStyle:
        """
        إنشاء نمط المحتوى الرئيسي
        """
        if language == 'ar':
            return ParagraphStyle(
                'ArabicContent',
                parent=self.styles['Normal'],
                fontName='Arabic',
                fontSize=11,
                textColor=black,
                spaceAfter=12,
                alignment=TA_RIGHT,
                rightIndent=0,
                wordWrap='CJK'
            )
        else:
            return ParagraphStyle(
                'EnglishContent',
                parent=self.styles['Normal'],
                fontName='English',
                fontSize=11,
                textColor=black,
                spaceAfter=12,
                alignment=TA_LEFT,
                wordWrap='CJK'
            )
    
    def _format_document_info(self, data: Dict[str, Any], language: str) -> str:
        """
        تنسيق معلومات المستند
        """
        if language == 'ar':
            info_lines = [
                f"الملف: {data.get('filename', 'غير معروف')}",
                f"اللغة: {data.get('language_name', 'غير معروفة')}",
                f"مدة التسجيل: {data.get('duration', 0):.1f} ثانية",
                f"ثقة التحويل: {data.get('confidence', 0)*100:.1f}%",
                f"عدد الفقرات: {len(data.get('formatting_info', {}).get('paragraphs', []))}",
                f"تم الإنشاء: {data.get('created_at', '')}"
            ]
            return '<br/>'.join(info_lines)
        else:
            info_lines = [
                f"File: {data.get('filename', 'Unknown')}",
                f"Language: {data.get('language_name', 'Unknown')}",
                f"Duration: {data.get('duration', 0):.1f} seconds",
                f"Confidence: {data.get('confidence', 0)*100:.1f}%",
                f"Paragraphs: {len(data.get('formatting_info', {}).get('paragraphs', []))}",
                f"Created: {data.get('created_at', '')}"
            ]
            return '<br/>'.join(info_lines)
    
    def _reshape_arabic_text(self, text: str) -> str:
        """
        إعادة تشكيل النص العربي للتنسيق الصحيح في PDF
        """
        try:
            reshaped_text = reshape(text)
            return get_display(reshaped_text)
        except Exception as e:
            print(f"Arabic reshaping error: {e}")
            return text
    
    def generate_document(self, file_id: str, document_type: str = 'pdf',
                        include_timestamps: bool = False,
                        include_speaker_diarization: bool = False) -> Dict[str, Any]:
        """
        توليد مستند من نتائج التحويل
        """
        try:
            # تحميل نتائج التحويل
            transcription_path = os.path.join(settings.output_dir, f"{file_id}_transcription.json")
            if not os.path.exists(transcription_path):
                return {'success': False, 'error': 'Transcription results not found'}
            
            with open(transcription_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # إعداد مسار الإخراج
            if document_type == 'pdf':
                output_path = os.path.join(settings.output_dir, f"{file_id}_document.pdf")
                result = self.generate_pdf(data, output_path)
            elif document_type == 'docx':
                output_path = os.path.join(settings.output_dir, f"{file_id}_document.docx")
                result = self.generate_docx(data, output_path)
            else:
                return {'success': False, 'error': f'Unsupported document type: {document_type}'}
            
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}


document_generator = DocumentGenerator()