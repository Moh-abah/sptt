from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from app.models.schemas import DocumentRequest, DocumentResponse
from app.services.document_generator import document_generator
from app.config import settings
import os
import json
import aiofiles
from datetime import datetime

router = APIRouter()

document_generation_status = {}

async def generate_document_background(file_id: str, document_type: str, include_timestamps: bool, include_speaker_diarization: bool):
    """
    توليد المستند في الخلفية
    """
    try:
        document_generation_status[file_id] = {"status": "processing", "progress": 0}
        
        # تحميل بيانات التحويل
        transcription_path = os.path.join(settings.output_dir, f"{file_id}_transcription.json")
        if not os.path.exists(transcription_path):
            document_generation_status[file_id] = {"status": "failed", "error": "Transcription results not found"}
            return
        
        async with aiofiles.open(transcription_path, 'r', encoding='utf-8') as f:
            data = json.loads(await f.read())
        
        document_generation_status[file_id]["progress"] = 50
        
        # إضافة معلومات إضافية
        data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data['file_id'] = file_id
        
        # توليد المستند
        if document_type == 'pdf':
            output_path = os.path.join(settings.output_dir, f"{file_id}_document.pdf")
            result = document_generator.generate_pdf(data, output_path)
        elif document_type == 'docx':
            output_path = os.path.join(settings.output_dir, f"{file_id}_document.docx")
            result = document_generator.generate_docx(data, output_path)
        else:
            document_generation_status[file_id] = {"status": "failed", "error": "Unsupported document type"}
            return
        
        document_generation_status[file_id]["progress"] = 100
        
        if result['success']:
            document_generation_status[file_id] = {
                "status": "completed",
                "result": result,
                "document_path": output_path,
                "document_type": document_type
            }
        else:
            document_generation_status[file_id] = {
                "status": "failed",
                "error": result.get('error', 'Unknown error')
            }
            
    except Exception as e:
        document_generation_status[file_id] = {
            "status": "failed",
            "error": str(e)
        }

@router.post("/generate-document")
async def generate_document(background_tasks: BackgroundTasks, request: DocumentRequest):
    """
    إنشاء مستند من النص المحول
    """
    try:
        # التحقق من وجود نتائج التحويل
        transcription_path = os.path.join(settings.output_dir, f"{request.file_id}_transcription.json")
        if not os.path.exists(transcription_path):
            raise HTTPException(status_code=404, detail="نتائج التحويل غير موجودة")
        
        # بدء توليد المستند في الخلفية
        background_tasks.add_task(
            generate_document_background,
            request.file_id,
            request.document_type,
            request.include_timestamps,
            request.include_speaker_diarization
        )
        
        return {
            "message": "بدأ إنشاء المستند",
            "file_id": request.file_id,
            "document_type": request.document_type,
            "status": "processing",
            "estimated_time": "30-60 ثانية"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في إنشاء المستند: {str(e)}")

@router.get("/document-status/{file_id}")
async def get_document_status(file_id: str):
    """
    الحصول على حالة توليد المستند
    """
    status_info = document_generation_status.get(file_id, {"status": "not_found"})
    
    if status_info.get("status") == "completed":
        return {
            "status": "completed",
            "file_id": file_id,
            "result": status_info.get("result"),
            "document_type": status_info.get("document_type")
        }
    elif status_info.get("status") == "failed":
        return {
            "status": "failed",
            "file_id": file_id,
            "error": status_info.get("error")
        }
    else:
        return {
            "status": status_info.get("status", "unknown"),
            "file_id": file_id,
            "progress": status_info.get("progress", 0)
        }

@router.get("/download/{file_id}")
async def download_document(file_id: str, format: str = "pdf"):
    """
    تنزيل المستند النهائي
    """
    try:
        # تحديد مسار الملف بناءً على التنسيق
        if format.lower() == "pdf":
            document_path = os.path.join(settings.output_dir, f"{file_id}_document.pdf")
            media_type = "application/pdf"
            filename = f"lecture_transcript_{file_id}.pdf"
        elif format.lower() == "docx":
            document_path = os.path.join(settings.output_dir, f"{file_id}_document.docx")
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            filename = f"lecture_transcript_{file_id}.docx"
        else:
            raise HTTPException(status_code=400, detail="تنسيق غير مدعوم. استخدم 'pdf' أو 'docx'")
        
        # التحقق من وجود الملف
        if not os.path.exists(document_path):
            raise HTTPException(status_code=404, detail="المستند غير موجود")
        
        # إرجاع الملف للتنزيل
        return FileResponse(
            path=document_path,
            media_type=media_type,
            filename=filename
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في تنزيل المستند: {str(e)}")

@router.get("/available-documents/{file_id}")
async def get_available_documents(file_id: str):
    """
    الحصول على قائمة المستندات المتاحة لملف معين
    """
    available_docs = []
    
    pdf_path = os.path.join(settings.output_dir, f"{file_id}_document.pdf")
    docx_path = os.path.join(settings.output_dir, f"{file_id}_document.docx")
    
    if os.path.exists(pdf_path):
        available_docs.append({
            "format": "pdf",
            "size": os.path.getsize(pdf_path),
            "created": datetime.fromtimestamp(os.path.getctime(pdf_path)).isoformat()
        })
    
    if os.path.exists(docx_path):
        available_docs.append({
            "format": "docx",
            "size": os.path.getsize(docx_path),
            "created": datetime.fromtimestamp(os.path.getctime(docx_path)).isoformat()
        })
    
    return {
        "file_id": file_id,
        "available_documents": available_docs,
        "total_count": len(available_docs)
    }
