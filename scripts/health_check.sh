  #!/bin/bash
  
  echo "فحص صحة نظام تحويل المحاضرات..."
  
  # فحص endpoint الصحة
  response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8802/health)
  
  if [ "$response" -eq 200 ]; then
      echo "✅ التطبيق يعمل بشكل صحيح"
      
      # الحصول على تفاصيل الصحة
      health_details=$(curl -s http://localhost:8802/health)
      echo "تفاصيل الصحة:"
      echo "$health_details" | python3 -m json.tool
  else
      echo "❌ هناك مشكلة في التطبيق. رمز الاستجابة: $response"
      exit 1
  fi
  
  # فحص استخدام التخزين
  echo ""
  echo "فحص استخدام التخزين..."
  storage_info=$(curl -s http://localhost:8802/api/v1/storage/usage)
  echo "$storage_info" | python3 -m json.tool