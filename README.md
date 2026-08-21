# تحلیل خودکار داده

این پروژه یک وب‌اپلیکیشن برای پروفایل‌سازی و تحلیل اولیه‌ی دیتاست‌های جدولی است. کاربر یک فایل `CSV` یا `XLSX` آپلود می‌کند؛ بک‌اند با استفاده از `pandas` شاخص‌های آماری و کیفیت داده را محاسبه می‌کند و سپس خلاصه‌ی این اطلاعات را برای تولید یک گزارش فارسی به مدل انتخاب‌شده در OpenRouter می‌فرستد.

## هدف پروژه

هدف پروژه این است که مرحله‌ی ابتدایی تحلیل اکتشافی داده (EDA) سریع‌تر و قابل‌فهم‌تر شود. خروجی پروفایل شامل موارد زیر است:

- تعداد ردیف‌ها، ستون‌ها و رکوردهای تکراری
- مقادیر گمشده و ستون‌های ثابت یا با کاردینالیتی بالا
- خلاصه‌ی آماری ستون‌های عددی
- تشخیص تقریبی داده‌های پرت با روش IQR
- مقادیر پرتکرار ستون‌های دسته‌ای
- بازه‌ی ستون‌های زمانی
- جفت ستون‌های عددی با بیشترین همبستگی
- گزارش متنی فارسی و پیشنهادهای اولیه برای ادامه‌ی EDA

## ساختار مهم پروژه

```text
.
├── app/
│   ├── main.py                         # API و سرو کردن رابط کاربری
│   ├── extract_data_profile.py         # منطق پروفایل‌سازی و OpenRouter client
│   └── dataset_profiler_formal.html    # رابط کاربری وب
├── requirements.txt
├── Dockerfile
└── .env                                # محلی؛ نباید commit شود
```

## لینک پروژه روی هاست 
- https://automated-data-analysis-fote.onrender.com/
- افرادی که قصد دارند صرفا عملکرد اپلیکیشن را بدون درگیر شدن با پیچیدگی‌های فنی مشاهده کنند به لینک بالا مراجعه کنند. 
- برای اجرا روی سیستم شخصی به عنوان لوکال هاست به راهنمای بخش بعد مراجعه کنید.

## پیش‌نیازها برای اجرای پروژه روی سیستم شخصی

- Python 3.11 یا بالاتر
- برای اجرای Docker: Docker Desktop
- یک کلید API برای OpenRouter

کلید را در فایل `.env` در ریشه‌ی پروژه قرار دهید:

```env
OPENROUTER_API_KEY=your_api_key_here
```

فایل `.env` را در Git یا Docker image قرار ندهید. در اجرای Docker، آن را با گزینه‌ی `--env-file` به کانتینر می‌دهیم.
نکته مهم : در کد جاوااسکریپت API_URL را برابر با http://localhost:8000 قرار دهید. 

## اجرای محلی با محیط مجازی

در PowerShell ویندوز:

```powershell
python -m venv .venv
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& PathTo.venv\.venv\Scripts\Activate.ps1)
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

سپس رابط کاربری را در آدرس زیر باز کنید:

```text
http://127.0.0.1:8000/
```

در این حالت FastAPI هم فایل HTML را سرو می‌کند و هم API را در اختیار دارد؛ بنابراین برای اجرای پروژه‌ی اصلی به سرور جداگانه‌ی `python -m http.server` نیاز نیست.

اگر بخواهید فرانت را جداگانه در حالت توسعه اجرا کنید، در ترمینال دوم از پوشه‌ی `app` این دستور را بزنید:

```powershell
python -m http.server 8080
```

و سپس به آدرس زیر بروید:

```text
http://127.0.0.1:8080/dataset_profiler_formal.html
```

در این حالت فرانت درخواست خود را به `http://localhost:8000/api/profile` می‌فرستد و بک‌اند باید هم‌زمان روی پورت ۸۰۰۰ در حال اجرا باشد.

## اجرای پروژه با Docker

محیط مجازی ویندوز وارد image نمی‌شود. Docker یک محیط لینوکسی مستقل دارد و وابستگی‌های `requirements.txt` را هنگام build داخل image نصب می‌کند.

از ریشه‌ی پروژه image را بسازید:

```powershell
docker build -t dataset-profiler .
```

سپس کانتینر را اجرا کنید:

```powershell
docker run --rm --name dataset-profiler -p 8000:8000 --env-file .env dataset-profiler
```

رابط کاربری در این آدرس در دسترس خواهد بود:

```text
http://localhost:8000/
```

آدرس‌های کاربردی دیگر:

```text
http://localhost:8000/health
http://localhost:8000/docs
```

برای توقف کانتینر، `Ctrl+C` بزنید. گزینه‌ی `--rm` باعث می‌شود کانتینر متوقف‌شده به‌صورت خودکار حذف شود.

## API

### `POST /api/profile`

این endpoint یک درخواست `multipart/form-data` دریافت می‌کند:

- `file`: فایل با پسوند `CSV` یا `XLSX`
- `model`: نام مدل OpenRouter؛ اختیاری است و مقدار پیش‌فرض دارد

نمونه‌ی تست با PowerShell:

```powershell
curl.exe -X POST "http://localhost:8000/api/profile" `
	-F "file=@C:\path\to\data.csv" `
	-F "model=openai/gpt-oss-20b:free"
```

پاسخ شامل فیلدهای زیر است:

- `report`: گزارش Markdown تولیدشده توسط مدل
- `profile`: پروفایل محاسبه‌شده توسط بک‌اند
- `file_name`: نام فایل آپلودشده

برای درخواست `GET` به همین مسیر، فقط یک پیام راهنما برگردانده می‌شود؛ آپلود واقعی باید با `POST` انجام شود.

## نکات شبکه و VPN

اتصال به OpenRouter از داخل کانتینر به تنظیمات Docker Desktop و VPN سیستم‌عامل بستگی دارد. در بسیاری از VPNها کانتینر از اتصال میزبان استفاده می‌کند، اما برخی VPNها فقط ترافیک برنامه‌های ویندوز را مسیریابی می‌کنند و ترافیک Docker را پوشش نمی‌دهند. اگر درخواست OpenRouter داخل کانتینر timeout شد، ابتدا اتصال شبکه را از داخل کانتینر بررسی کنید و تنظیمات Docker Desktop یا VPN را بررسی کنید.

## نکات امنیتی

- کلید OpenRouter را در کد، README یا Git قرار ندهید.
- فایل `.env` را به repository اضافه نکنید.
- برای محیط production، مقدار `allow_origins` در `app/main.py` را به دامنه‌های واقعی محدود کنید.
- برای فایل‌های بزرگ، محدودیت حجم و احراز هویت endpoint را به‌صورت جداگانه اضافه کنید.
