#!/bin/bash

echo "تنظيف الملفات المؤقتة..."

# حذف الملفات الأقدم من 24 ساعة
find ./storage/temp -type f -mtime +1 -delete
find ./storage/output -type f -mtime +1 -delete

echo "تم التنظيف بنجاح"