from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import aiofiles
import os
from app.config import settings
from app.utils.file_utils import generate_file_id, validate_audio_file
from app.services.audio_processor import audio_processor
from app.services.noise_reduction import noise_reducer

router = APIRouter()

async def process_audio_background(file_id: str, filename: str):
    """
    معالجة الصوت في الخلفية
    """
    try:
        input_path = os.path.join(settings.temp_dir, f"{file_id}_{filename}")
        processed_path = os.path.join(settings.temp_dir, f"{file_id}_processed.wav")
        
        # Convert to WAV 16kHz
        if audio_processor.convert_to_wav(input_path, processed_path):
            # Apply noise reduction
            cleaned_path = os.path.join(settings.temp_dir, f"{file_id}_cleaned.wav")
            if noise_reducer.reduce_noise(processed_path, cleaned_path):
                # Update file status
                return True
        return False
    except Exception as e:
        print(f"Background processing error: {e}")
        return False

@router.post("/upload")
async def upload_audio(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    رفع ملف صوتي للمعالجة
    """
    try:
        # Validate file
        is_valid, error_msg = await validate_audio_file(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Generate unique file ID
        file_id = generate_file_id()
        temp_path = os.path.join(settings.temp_dir, f"{file_id}_{file.filename}")
        
        # Save file temporarily
        async with aiofiles.open(temp_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
        
        # Start background processing
        background_tasks.add_task(process_audio_background, file_id, file.filename)
        
        return JSONResponse({
            "file_id": file_id,
            "filename": file.filename,
            "message": "تم رفع الملف بنجاح ويجري معالجته",
            "status": "processing",
            "estimated_time": "2-5 دقائق حسب حجم الملف"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في رفع الملف: {str(e)}")

@router.get("/upload-status/{file_id}")
async def get_upload_status(file_id: str):
    """
    التحقق من حالة معالجة الملف
    """
    # Check if processed files exist
    processed_path = os.path.join(settings.temp_dir, f"{file_id}_cleaned.wav")
    if os.path.exists(processed_path):
        return {"status": "completed", "file_id": file_id}
    elif os.path.exists(os.path.join(settings.temp_dir, f"{file_id}_processed.wav")):
        return {"status": "processing", "file_id": file_id}
    else:
        return {"status": "uploaded", "file_id": file_id}
