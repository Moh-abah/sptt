#!/bin/bash

echo "بدء نشر نظام تحويل المحاضرات الصوتية..."

# إنشاء المجلدات اللازمة
mkdir -p models/whisper-medium
mkdir -p storage/temp
mkdir -p storage/output
chmod +x scripts/install_fonts.sh
./scripts/install_fonts.sh
echo "تم النشر بنجاح!"

# بناء وتشغيل الحاوية
docker-compose down
docker-compose build
docker-compose up -d

echo "تم النشر بنجاح!"
echo "التطبيق يعمل على: http://localhost:8802"
echo "لوحة التحكم: http://localhost:8802/docs"