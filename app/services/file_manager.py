import os
import shutil
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.config import settings

class FileManager:
    def __init__(self):
        self.temp_dir = settings.temp_dir
        self.output_dir = settings.output_dir
        self.cleanup_hours = settings.cleanup_hours
    
    def get_file_info(self, file_id: str) -> Dict[str, Optional[str]]:
        # \"\"\"
        # الحصول على معلومات ملف معين
        # \"\"\"
        file_info = {}
        
        # البحث في المجلد المؤقت
        for filename in os.listdir(self.temp_dir):
            if file_id in filename:
                file_path = os.path.join(self.temp_dir, filename)
                file_info[filename] = {
                    'path': file_path,
                    'size': os.path.getsize(file_path),
                    'created': datetime.fromtimestamp(os.path.getctime(file_path)),
                    'type': 'temp'
                }
        
        # البحث في مجلد الإخراج
        for filename in os.listdir(self.output_dir):
            if file_id in filename:
                file_path = os.path.join(self.output_dir, filename)
                file_info[filename] = {
                    'path': file_path,
                    'size': os.path.getsize(file_path),
                    'created': datetime.fromtimestamp(os.path.getctime(file_path)),
                    'type': 'output'
                }
        
        return file_info
    
    def cleanup_old_files(self) -> Dict[str, int]:
        # \"\"\"
        # تنظيف الملفات القديمة تلقائياً
        # \"\"\"
        deleted_temp = self._cleanup_directory(self.temp_dir)
        deleted_output = self._cleanup_directory(self.output_dir)
        
        return {
            'deleted_temp_files': deleted_temp,
            'deleted_output_files': deleted_output,
            'total_deleted': deleted_temp + deleted_output
        }
    
    def _cleanup_directory(self, directory: str) -> int:
        # \"\"\"
        # تنظيف ملفات مجلد معين
        # \"\"\"
        deleted_count = 0
        cutoff_time = datetime.now() - timedelta(hours=self.cleanup_hours)
        
        try:
            for filename in os.listdir(directory):
                file_path = os.path.join(directory, filename)
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_time < cutoff_time:
                        os.remove(file_path)
                        deleted_count += 1
        except Exception as e:
            print(f"Error cleaning directory {directory}: {e}")
        
        return deleted_count
    
    def get_storage_usage(self) -> Dict[str, float]:
        # \"\"\"
        # الحصول على إحصائيات استخدام التخزين
        # \"\"\"
        temp_usage = self._get_directory_size(self.temp_dir)
        output_usage = self._get_directory_size(self.output_dir)
        total_usage = temp_usage + output_usage
        
        return {
            'temp_dir_mb': temp_usage,
            'output_dir_mb': output_usage,
            'total_usage_mb': total_usage,
            'temp_file_count': len(os.listdir(self.temp_dir)),
            'output_file_count': len(os.listdir(self.output_dir))
        }
    
    def _get_directory_size(self, directory: str) -> float:
        # \"\"\"
        # حساب حجم المجلد بالميغابايت
        # \"\"\"
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
        except Exception as e:
            print(f"Error calculating directory size {directory}: {e}")
        
        return total_size / (1024 * 1024)  # Convert to MB
    
    def delete_file_by_id(self, file_id: str) -> Dict[str, int]:
        # \"\"\"
        # حذف جميع ملفات معرّف ملف محدد
        # \"\"\"
        deleted_count = 0
        file_info = self.get_file_info(file_id)
        
        for filename, info in file_info.items():
            try:
                os.remove(info['path'])
                deleted_count += 1
            except Exception as e:
                print(f"Error deleting file {filename}: {e}")
        
        return {
            'file_id': file_id,
            'deleted_files': deleted_count,
            'total_files_found': len(file_info)
        }

file_manager = FileManager()