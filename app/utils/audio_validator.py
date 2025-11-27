import os
import magic
from fastapi import UploadFile
from app.config import settings
from app.services.audio_processor import audio_processor

class AudioValidator:
    @staticmethod
    async def comprehensive_validation(file: UploadFile):
        """
        تحقق شامل من الملف الصوتي
        """
        # Basic extension check
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in settings.supported_formats:
            return False, f"تنسيق الملف غير مدعوم. التنسيقات المدعومة: {', '.join(settings.supported_formats)}"
        
        # File size check (max 100MB)
        max_size = 100 * 1024 * 1024
        file.file.seek(0, 2)  # move to end
        file_size = file.file.tell()
        file.file.seek(0)     # reset pointer
        
        if file_size > max_size:
            return False, "حجم الملف يتجاوز الحد المسموح (100MB)"
        
        if file_size < 1024:  # 1KB
            return False, "الملف صغير جداً"
        
        # MIME type validation
        mime = magic.Magic(mime=True)
        file_content = await file.read(1024)
        await file.seek(0)
        
        mime_type = mime.from_buffer(file_content)
        valid_audio_mimes = [
            'audio/mpeg', 'audio/wav', 'audio/x-wav', 'audio/mp4',
            'audio/x-m4a', 'audio/webm', 'audio/ogg'
        ]
        
        if mime_type not in valid_audio_mimes:
            return False, "نوع الملف الصوتي غير مدعوم"
        
        return True, "الملف صالح للمعالجة"
    
    @staticmethod
    def validate_audio_quality(file_path: str):
        """
        التحقق من جودة الملف الصوتي
        """
        try:
            info = audio_processor.get_audio_info(file_path)
            
            # Check duration
            if info["duration_seconds"] < 1:
                return False, "مدة الملف أقل من ثانية واحدة"
            
            if info["duration_seconds"] > 3600:  # 1 hour
                return False, "مدة الملف تتجاوز ساعة واحدة"
            
            # Check sample rate (should be at least 8kHz)
            if info["sample_rate"] < 8000:
                return False, "معدل العينات منخفض جداً"
            
            return True, "جودة الملف مقبولة"
            
        except Exception as e:
            return False, f"خطأ في فحص الجودة: {str(e)}"

audio_validator = AudioValidator()
