#!/bin/bash

echo "تثبيت الخطوط العربية..."

# إنشاء المجلد إذا لم يكن موجوداً
mkdir -p fonts

# تحميل خط عربي مجاني (Amiri)
if [ ! -f "fonts/arabic.ttf" ]; then
    echo "تحميل خط Amiri العربي..."
    wget -O fonts/arabic.ttf "https://github.com/alfatype/amiri-font/releases/download/1.000/Amiri-0.109.ttf"
fi

# نسخ الخطوط إلى مجلد النظام إذا لزم الأمر
if [ -d "/usr/share/fonts/truetype/" ]; then
    sudo cp fonts/arabic.ttf /usr/share/fonts/truetype/
    sudo fc-cache -f -v
fi

echo "تم تثبيت الخطوط بنجاح"