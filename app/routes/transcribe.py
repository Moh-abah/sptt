from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import TranscriptionRequest, TranscriptionResponse, ProcessingStatusResponse
from app.services.asr_service import asr_service
from app.config import settings
import os
import json
import aiofiles
from app.services.language_detector import language_detector
from app.services.text_formatter import text_formatter
from app.services.term_corrector import term_corrector
router = APIRouter()

# In-memory storage for transcription status (in production, use Redis or database)
transcription_status = {}

async def process_transcription_background(
    file_id: str,
    audio_path: str,
    language: str = "auto",
    enable_formatting: bool = True
):
    """
    معالجة التحويل في الخلفية
    """
    try:
        transcription_status[file_id] = {"status": "processing", "progress": 0}
        
        # Load ASR model if not loaded
        if not asr_service.model_loaded:
            asr_service.load_model()
        
        transcription_status[file_id]["progress"] = 50
        
        # Perform transcription
        result = asr_service.transcribe_audio(audio_path, language)
        
        # Apply text formatting if enabled
        if enable_formatting:
            formatted_result = text_formatter.format_transcription(
                result['text'], result['language']
            )
            result['formatted_text'] = formatted_result['formatted_text']
            result['formatting_info'] = formatted_result
            
            # Apply term correction
            corrected_result = term_corrector.correct_text(
                result['formatted_text'], result['language']
            )
            result['corrected_text'] = corrected_result['enhanced_text']
            result['correction_info'] = corrected_result
        
        transcription_status[file_id]["progress"] = 75
        
        # Format segments with timestamps if available
        if 'segments' in result and enable_formatting:
            formatted_segments = text_formatter.format_with_timestamps(result['segments'])
            result['formatted_segments'] = formatted_segments
        
        # Save transcription result
        output_path = os.path.join(settings.output_dir, f"{file_id}_transcription.json")
        async with aiofiles.open(output_path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(result, ensure_ascii=False, indent=2))
        
        # Update status
        transcription_status[file_id] = {
            "status": "completed", 
            "progress": 100,
            "result": result,
            "output_path": output_path
        }
        
    except Exception as e:
        transcription_status[file_id] = {
            "status": "failed", 
            "error": str(e),
            "progress": 100
        }






@router.post("/transcribe")
async def transcribe_audio(background_tasks: BackgroundTasks, request: TranscriptionRequest):
    """
    تحويل الصوت إلى نص
    """
    try:
        # Check if cleaned audio file exists
        cleaned_path = os.path.join(settings.temp_dir, f"{request.file_id}_cleaned.wav")
        if not os.path.exists(cleaned_path):
            raise HTTPException(status_code=404, detail="الملف الصوتي غير موجود أو لم يكتمل معالجته بعد")



        # Start background transcription
        background_tasks.add_task(
            process_transcription_background, 
            request.file_id, 
            cleaned_path, 
            request.language,
            request.enable_formatting
        )


        return {
            "message": "بدأ تحويل الصوت إلى نص",
            "file_id": request.file_id,
            "status": "processing",
            "estimated_time": "1-10 دقائق حسب مدة الملف",
            "formatting_enabled": request.enable_formatting
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في بدء التحويل: {str(e)}")





@router.get("/transcription-status/{file_id}")
async def get_transcription_status(file_id: str) -> ProcessingStatusResponse:
    """
    الحصول على حالة التحويل
    """
    status_info = transcription_status.get(file_id, {"status": "not_found"})
    
    # If completed, return the result
    if status_info.get("status") == "completed":
        return ProcessingStatusResponse(
            status="completed",
            file_id=file_id,
            details=status_info.get("result")
        )
    elif status_info.get("status") == "failed":
        return ProcessingStatusResponse(
            status="failed", 
            file_id=file_id,
            details={"error": status_info.get("error")}
        )
    else:
        return ProcessingStatusResponse(
            status=status_info.get("status", "unknown"),
            file_id=file_id,
            details={"progress": status_info.get("progress", 0)}
        )

@router.get("/transcription/{file_id}")
async def get_transcription(file_id: str):
    """
    الحصول على نتائج التحويل
    """
    try:
        # Check if transcription result exists
        output_path = os.path.join(settings.output_dir, f"{file_id}_transcription.json")
        if os.path.exists(output_path):
            async with aiofiles.open(output_path, 'r', encoding='utf-8') as f:
                result = json.loads(await f.read())
            
            return {
                "file_id": file_id,
                "status": "completed",
                "result": result
            }
        else:
            # Check if still processing
            status_info = transcription_status.get(file_id, {})
            if status_info.get("status") == "processing":
                return {"status": "processing", "file_id": file_id}
            else:
                raise HTTPException(status_code=404, detail="نتائج التحويل غير موجودة")
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في الحصول على النتائج: {str(e)}")


@router.post("/format-text")
async def format_text(text: str, language: str = "auto"):
    """
    تنسيق نص معين
    """
    try:
        formatted_result = text_formatter.format_transcription(text, language)
        return formatted_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في تنسيق النص: {str(e)}")

@router.post("/correct-terms")
async def correct_terms(text: str, language: str = "auto"):
    """
    تصحيح المصطلحات في نص معين
    """
    try:
        correction_result = term_corrector.correct_text(text, language)
        return correction_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في تصحيح المصطلحات: {str(e)}")

@router.post("/extract-terms")
async def extract_terms(text: str, language: str = "auto"):
    """
    استخراج المصطلحات العلمية من نص معين
    """
    try:
        terms = term_corrector.extract_scientific_terms(text, language)
        return {"extracted_terms": terms, "total_count": len(terms)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في استخراج المصطلحات: {str(e)}")




@router.get("/supported-languages")
async def get_supported_languages():
    """
    الحصول على اللغات المدعومة
    """
    return {
        "supported_languages": asr_service.get_supported_languages(),
        "auto_detection": True
    }







@router.post("/detect-language")
async def detect_language_from_audio(file_id: str):
    """
    كشف اللغة من الملف الصوتي
    """
    try:
        cleaned_path = os.path.join(settings.temp_dir, f"{file_id}_cleaned.wav")
        if not os.path.exists(cleaned_path):
            raise HTTPException(status_code=404, detail="الملف الصوتي غير موجود")
        
        result = asr_service.detect_language(cleaned_path)
        return {"file_id": file_id, "detection_result": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في كشف اللغة: {str(e)}")
