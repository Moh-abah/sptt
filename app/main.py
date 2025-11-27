from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.services.asr_service import asr_service
from app.routes import audio, transcribe, documents, management
from app.services.cleanup_service import cleanup_service
import asyncio
from app.services.file_manager import file_manager

app.include_router(documents.router, prefix="/api/v1", tags=["documents"])
app.include_router(management.router, prefix="/api/v1", tags=["management"])

app = FastAPI(
    title="Speech to Text System",
    description="نظام متكامل لتحويل المحاضرات الصوتية إلى نصوص منسقة",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(audio.router, prefix="/api/v1", tags=["audio"])
app.include_router(transcribe.router, prefix="/api/v1", tags=["transcription"])
app.include_router(documents.router, prefix="/api/v1", tags=["documents"])

@app.get("/")
async def root():
    return {"message": "مرحباً بك في نظام تحويل المحاضرات الصوتية", "status": "active"}


@app.on_event("startup")
async def startup_event():
    # \"\"\"
    # بدء المهام الخلفية عند تشغيل التطبيق
    # \"\"\"
    # بدء خدمة التنظيف التلقائي
    asyncio.create_task(cleanup_service.start_cleanup_scheduler())
    print("Cleanup service started")




@app.get("/health")
async def health_check():


    storage_info = file_manager.get_storage_usage()

 
    return {
        "status": "healthy", 
        "service": "speech-to-text",
        "model_loaded": asr_service.model_loaded,
        "supported_languages": asr_service.get_supported_languages(),
        "storage_usage": storage_info,
        "cleanup_service_running": cleanup_service.is_running        
    }