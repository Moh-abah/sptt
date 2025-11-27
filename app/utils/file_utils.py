import os
import uuid
import magic
from fastapi import UploadFile
from app.config import settings
from app.utils.audio_validator import audio_validator

def generate_file_id():
    """
    إنشاء معرف فريد للملف
    """
    return str(uuid.uuid4())

async def validate_audio_file(file: UploadFile):
    """
    التحقق من صحة الملف الصوتي
    """
    # Check file extension
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.supported_formats:
        return False, f"تنسيق الملف غير مدعوم. التنسيقات المدعومة: {', '.join(settings.supported_formats)}"
    
    # Check file size (max 100MB)
    max_size = 100 * 1024 * 1024
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > max_size:
        return False, "حجم الملف يتجاوز الحد المسموح (100MB)"
    
    # Check MIME type
    mime = magic.Magic(mime=True)
    file_content = await file.read(1024)  # Read first 1KB for MIME detection
    await file.seek(0)  # Reset to beginning
    
    mime_type = mime.from_buffer(file_content)
    if not mime_type.startswith('audio/'):
        return False, "الملف ليس ملفاً صوتياً صالحاً"
    
    return True, "الملف صالح"


async def validate_audio_file(file: UploadFile):

    # التحقق من صحة الملف الصوتي (النسخة المحسنة)

    return await audio_validator.comprehensive_validation(file)