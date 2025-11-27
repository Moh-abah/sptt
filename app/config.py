import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Application settings
    app_name: str = "Speech to Text System"
    model_size: str = os.getenv("MODEL_SIZE", "medium")
    
    # File settings
    temp_dir: str = os.getenv("TEMP_DIR", "/app/storage/temp")
    output_dir: str = os.getenv("OUTPUT_DIR", "/app/storage/output")
    cleanup_hours: int = int(os.getenv("CLEANUP_HOURS", "24"))
    
    # Supported audio formats
    supported_formats: list = [".mp3", ".wav", ".m4a", ".webm"]
    
    # Model paths
    model_path: str = f"/app/models/whisper-{model_size}"
    
    class Config:
        env_file = ".env"

settings = Settings()