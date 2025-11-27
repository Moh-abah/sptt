import asyncio
import schedule
import time
from datetime import datetime
from app.services.file_manager import file_manager
from app.config import settings

class CleanupService:
    def __init__(self):
        self.is_running = False
    
    async def start_cleanup_scheduler(self):
        # \"\"\"
        # بدء جدولة التنظيف التلقائي
        # \"\"\"
        if self.is_running:
            return
        
        self.is_running = True
        
        # جدولة التنظيف كل ساعة
        schedule.every(1).hours.do(self.run_cleanup)
        
        # تشغيل الجدولة في الخلفية
        while self.is_running:
            schedule.run_pending()
            await asyncio.sleep(60)  # التحقق كل دقيقة
    
    def run_cleanup(self):
        # \"\"\"
        # تنفيذ عملية التنظيف
        # \"\"\"
        try:
            print(f"[{datetime.now()}] Starting automatic cleanup...")
            result = file_manager.cleanup_old_files()
            print(f"[{datetime.now()}] Cleanup completed: {result}")
            return result
        except Exception as e:
            print(f"[{datetime.now()}] Cleanup error: {e}")
            return {'error': str(e)}
    
    def stop_cleanup_scheduler(self):
        # \"\"\"
        # إيقاف جدولة التنظيف
        # \"\"\"
        self.is_running = False

cleanup_service = CleanupService()