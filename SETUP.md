# راهنمای راه‌اندازی - Setup Guide

## نصب سریع

### 1. کلون کردن پروژه
```bash
git clone <repository-url>
cd sarafi_scarper
```

### 2. نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### 3. تنظیم فایل .env
```bash
# کپی کردن فایل نمونه
cp env.example .env

# ویرایش فایل .env (اختیاری)
# می‌توانید تنظیمات را تغییر دهید یا از مقادیر پیش‌فرض استفاده کنید
```

### 4. استخراج داده‌ها
```bash
python scraper.py
```

### 5. راه‌اندازی سرور
```bash
python backend.py
```

### 6. باز کردن مرورگر
```
http://localhost:5000
```

## تنظیمات پیشرفته

### تغییر پورت API

در فایل `.env`:
```env
API_PORT=8080
```

یا از متغیر محیطی:
```bash
export API_PORT=8080
python backend.py
```

### تغییر سطح Logging

برای مشاهده Log های بیشتر:
```env
LOG_LEVEL=DEBUG
```

سطح‌های موجود:
- `DEBUG`: جزئیات کامل
- `INFO`: اطلاعات عمومی (پیش‌فرض)
- `WARNING`: هشدارها
- `ERROR`: فقط خطاها
- `CRITICAL`: فقط خطاهای بحرانی

### تنظیم Cache

برای تغییر زمان Cache (به ثانیه):
```env
CACHE_TTL=600  # 10 دقیقه
```

برای غیرفعال کردن Cache، مقدار را `0` قرار دهید.

### تنظیم Timeout

برای تغییر Timeout درخواست‌های Scraper:
```env
SCRAPER_TIMEOUT=60  # 60 ثانیه
```

## عیب‌یابی

### مشکل: فایل .env خوانده نمی‌شود

1. مطمئن شوید که `python-dotenv` نصب شده است:
   ```bash
   pip install python-dotenv
   ```

2. مطمئن شوید که فایل `.env` در همان پوشه `config.py` است.

3. بررسی کنید که نام فایل دقیقاً `.env` باشد (نه `env` یا `.env.txt`).

### مشکل: تنظیمات اعمال نمی‌شوند

1. سرور را Restart کنید.

2. Cache را پاک کنید:
   ```bash
   curl -X POST http://localhost:5000/api/cache/clear
   ```

3. بررسی کنید که متغیرهای محیطی به درستی تنظیم شده‌اند:
   ```python
   from config import get_config
   print(get_config())
   ```

## محیط‌های مختلف

### Development
```env
API_DEBUG=True
LOG_LEVEL=DEBUG
CACHE_TTL=60
```

### Production
```env
API_DEBUG=False
LOG_LEVEL=INFO
CACHE_TTL=300
SCRAPER_TIMEOUT=30
```

## نکات امنیتی

1. **هرگز فایل `.env` را در Git Commit نکنید** (در `.gitignore` است)

2. برای Production، از متغیرهای محیطی سیستم استفاده کنید:
   ```bash
   export API_DEBUG=False
   export LOG_LEVEL=WARNING
   ```

3. برای Production، CORS را محدود کنید:
   ```env
   CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
   ```

## مثال‌های استفاده

### اجرای Scraper با تنظیمات سفارشی
```bash
SCRAPER_TIMEOUT=60 LOG_LEVEL=DEBUG python scraper.py
```

### اجرای Backend روی پورت دیگر
```bash
API_PORT=8080 python backend.py
```

### اجرای با تنظیمات Production
```bash
API_DEBUG=False LOG_LEVEL=WARNING python backend.py
```

