  #!/bin/bash
  
  echo "تفعيل التنظيف الفوري..."
  
  response=$(curl -s -X POST http://localhost:8802/api/v1/storage/cleanup)
  
  echo "نتيجة التنظيف:"
  echo "$response" | python3 -m json.tool