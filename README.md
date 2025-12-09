# صرافی اسکرپر - Exchange Scraper

این پروژه برای استخراج اطلاعات صرافی‌های ارز دیجیتال از سایت arzdigital.com و نمایش آن‌ها در یک رابط کاربری ساده طراحی شده است.

## ✨ ویژگی‌ها

- ✅ استخراج اطلاعات 50+ صرافی برتر
- ✅ ذخیره داده‌ها به صورت JSON
- ✅ API RESTful با Flask
- ✅ رابط کاربری زیبا و واکنش‌گرا
- ✅ سیستم Cache برای بهبود عملکرد
- ✅ Error Handling و Logging کامل
- ✅ XSS Protection در فرانت‌اند
- ✅ Retry Logic برای درخواست‌های API
- ✅ پشتیبانی از Query Parameters برای فیلتر و مرتب‌سازی
- ✅ پشتیبانی از فایل `.env` برای تنظیمات
- ✅ Validation و Sanitization داده‌ها
- ✅ توابع کمکی و Utilities
- ✅ Type Hints و Documentation کامل

## 📋 پیش‌نیازها

- Python 3.8+
- pip

## 🚀 نصب و راه‌اندازی

### 1. نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

### 2. استخراج داده‌ها

برای استخراج داده‌های جدید از سایت:

```bash
python scraper.py
```

این دستور داده‌ها را در فایل `exchanges.json` ذخیره می‌کند.

### 3. راه‌اندازی سرور

```bash
python backend.py
```

سرور روی آدرس `http://localhost:5000` اجرا می‌شود.

### 4. مشاهده رابط کاربری

مرورگر را باز کنید و به آدرس زیر بروید:

```
http://localhost:5000
```

## 📁 ساختار پروژه

```
sarafi_scarper/
├── scraper.py          # اسکریپت استخراج داده
├── backend.py          # سرور Flask
├── config.py           # فایل تنظیمات
├── utils.py            # توابع کمکی
├── index.html          # رابط کاربری
├── exchanges.json      # داده‌های استخراج شده
├── requirements.txt    # وابستگی‌های Python
├── env.example         # نمونه فایل تنظیمات
├── .env                # فایل تنظیمات (ایجاد کنید)
├── .gitignore          # فایل‌های نادیده گرفته شده
└── README.md          # این فایل
```

## 🔌 API Endpoints

### GET /api/exchanges
دریافت لیست تمام صرافی‌ها

**Query Parameters:**
- `sort`: مرتب‌سازی بر اساس فیلد (rank, persian_name, english_name)
- `order`: ترتیب (asc, desc) - پیش‌فرض: asc
- `limit`: محدود کردن تعداد نتایج

**مثال:**
```
GET /api/exchanges?sort=rank&order=desc&limit=10
```

**Response:**
```json
{
  "success": true,
  "count": 50,
  "data": [...],
  "timestamp": "2025-12-10T03:13:13.333333"
}
```

### GET /api/exchanges/<rank>
دریافت اطلاعات یک صرافی خاص بر اساس رتبه

**مثال:**
```
GET /api/exchanges/1
```

**Response:**
```json
{
  "success": true,
  "data": {
    "rank": 1,
    "persian_name": "بایننس",
    "english_name": "Binance",
    ...
  },
  "timestamp": "2025-12-10T03:13:13.333333"
}
```

### GET /api/stats
دریافت آمار کلی صرافی‌ها

**Response:**
```json
{
  "success": true,
  "data": {
    "total_exchanges": 50,
    "exchanges_with_volume": 45,
    "exchanges_with_growth": 40,
    "last_updated": "2025-12-10T03:13:13.333333"
  }
}
```

### POST /api/cache/clear
پاک کردن Cache (برای به‌روزرسانی داده‌ها)

## 📊 اطلاعات استخراج شده

برای هر صرافی اطلاعات زیر استخراج می‌شود:

- **رتبه** (Rank)
- **نام فارسی** (Persian Name)
- **نام انگلیسی** (English Name)
- **حجم معاملات روزانه** (Daily Volume)
- **درصد رشد** (Growth Percentage)
- **تعداد ارزها** (Number of Currencies)
- **تعداد جفت ارزها** (Number of Pairs)
- **عمق بازار** (Market Depth)
- **کارمزد** (Fees)
- **لینک صفحه صرافی** (URL)

## ⚙️ تنظیمات

### استفاده از فایل .env (پیشنهادی)

1. فایل `env.example` را کپی کنید:
   ```bash
   cp env.example .env
   ```

2. فایل `.env` را ویرایش کنید و تنظیمات مورد نظر خود را اعمال کنید:
   ```env
   API_HOST=0.0.0.0
   API_PORT=5000
   API_DEBUG=True
   SCRAPER_TIMEOUT=30
   CACHE_TTL=300
   LOG_LEVEL=INFO
   ```

### استفاده از متغیرهای محیطی

می‌توانید تنظیمات را از طریق متغیرهای محیطی تغییر دهید:

```bash
# Windows (PowerShell)
$env:API_PORT=5000
$env:API_DEBUG="True"

# Linux/Mac
export API_PORT=5000
export API_DEBUG=True
```

### تنظیمات موجود

| متغیر | توضیحات | پیش‌فرض |
|-------|---------|---------|
| `API_HOST` | آدرس میزبان API | `0.0.0.0` |
| `API_PORT` | پورت API | `5000` |
| `API_DEBUG` | حالت Debug | `True` |
| `SCRAPER_BASE_URL` | آدرس پایه سایت | `https://arzdigital.com` |
| `SCRAPER_TIMEOUT` | Timeout برای درخواست‌ها (ثانیه) | `30` |
| `JSON_FILE` | نام فایل JSON | `exchanges.json` |
| `CACHE_TTL` | زمان Cache (ثانیه) | `300` |
| `LOG_LEVEL` | سطح Logging | `INFO` |
| `FRONTEND_API_URL` | آدرس API برای فرانت | `http://localhost:5000/api/exchanges` |
| `CORS_ORIGINS` | مجوزهای CORS | `*` |

## 🔒 امنیت

- **XSS Protection**: تمام ورودی‌های کاربر در فرانت‌اند Escape می‌شوند
- **URL Validation**: لینک‌ها قبل از نمایش اعتبارسنجی می‌شوند
- **CORS**: پشتیبانی از CORS برای امنیت بیشتر
- **Error Handling**: مدیریت خطاها بدون افشای اطلاعات حساس

## 🐛 عیب‌یابی

### مشکل: داده‌ها استخراج نمی‌شوند
- اتصال اینترنت را بررسی کنید
- مطمئن شوید که سایت arzdigital.com در دسترس است
- لاگ‌ها را بررسی کنید

### مشکل: سرور اجرا نمی‌شود
- مطمئن شوید که پورت 5000 آزاد است
- وابستگی‌ها را دوباره نصب کنید: `pip install -r requirements.txt`

### مشکل: فرانت‌اند داده‌ها را نمایش نمی‌دهد
- مطمئن شوید که سرور در حال اجرا است
- Console مرورگر را برای خطاها بررسی کنید
- آدرس API را در `index.html` بررسی کنید

## 📝 لاگ‌ها

پروژه از سیستم Logging استفاده می‌کند. لاگ‌ها شامل:
- اطلاعات استخراج داده
- خطاهای API
- عملیات Cache
- درخواست‌های HTTP

## 🔄 به‌روزرسانی داده‌ها

برای به‌روزرسانی داده‌ها:

1. اسکریپت را دوباره اجرا کنید:
   ```bash
   python scraper.py
   ```

2. Cache را پاک کنید (اختیاری):
   ```bash
   curl -X POST http://localhost:5000/api/cache/clear
   ```

## 📄 مجوز

این پروژه برای استفاده شخصی و آموزشی طراحی شده است.

## 🤝 مشارکت

برای بهبود پروژه:
1. Fork کنید
2. Branch جدید ایجاد کنید
3. تغییرات را Commit کنید
4. Pull Request ارسال کنید

## 📞 پشتیبانی

در صورت بروز مشکل یا سوال، Issue ایجاد کنید.

---

**نکته**: این پروژه فقط برای اهداف آموزشی و نمایشی است. لطفاً قوانین سایت arzdigital.com را رعایت کنید.
