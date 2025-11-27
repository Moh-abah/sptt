from fastapi import APIRouter, HTTPException
from app.services.file_manager import file_manager
from app.services.cleanup_service import cleanup_service
from datetime import datetime

router = APIRouter()


@router.get("/storage/usage")
async def get_storage_usage():
    """
    الحصول على إحصائيات استخدام التخزين
    """
    try:
        usage_info = file_manager.get_storage_usage()
        return usage_info
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في الحصول على إحصائيات التخزين: {str(e)}"
        )


@router.post("/storage/cleanup")
async def trigger_cleanup():
    """
    تفعيل التنظيف اليدوي للملفات القديمة
    """
    try:
        result = file_manager.cleanup_old_files()
        return {
            "message": "تم التنظيف بنجاح",
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في التنظيف: {str(e)}"
        )


@router.get("/files/{file_id}")
async def get_file_info(file_id: str):
    """
    الحصول على معلومات ملف معين
    """
    try:
        file_info = file_manager.get_file_info(file_id)
        if not file_info:
            raise HTTPException(status_code=404, detail="الملف غير موجود")
        
        return {
            "file_id": file_id,
            "files": file_info,
            "total_files": len(file_info)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في الحصول على معلومات الملف: {str(e)}"
        )


@router.delete("/files/{file_id}")
async def delete_file(file_id: str):
    """
    حذف جميع ملفات معرّف محدد
    """
    try:
        result = file_manager.delete_file_by_id(file_id)
        return {
            "message": "تم حذف الملفات بنجاح",
            "result": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في حذف الملفات: {str(e)}"
        )


@router.get("/cleanup/status")
async def get_cleanup_status():
    """
    الحصول على حالة خدمة التنظيف
    """
    return {
        "cleanup_service_running": cleanup_service.is_running,
        "cleanup_interval_hours": 1,
        "next_cleanup": "كل ساعة"
    }


@router.get("/system/info")
async def get_system_info():
    """
    الحصول على معلومات النظام الكاملة
    """
    from app.services.asr_service import asr_service

    storage_info = file_manager.get_storage_usage()
    model_info = {
        "loaded": asr_service.model_loaded,
        "size": asr_service.model_size if asr_service.model_loaded else None,
        "supported_languages": asr_service.get_supported_languages()
    }

    return {
        "system_status": "running",
        "timestamp": datetime.now().isoformat(),
        "storage": storage_info,
        "model": model_info,
        "cleanup_service": {
            "running": cleanup_service.is_running,
            "cleanup_hours": 24
        },
        "supported_formats": ["mp3", "wav", "m4a", "webm"]
    }
