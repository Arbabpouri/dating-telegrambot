[English](README.md) · 🌐 **فارسی**

# 🎭 دوستینو (Doostino)

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-blue.svg)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telegram-Telethon%201.40-26A5E4.svg)](https://docs.telethon.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791.svg)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Cache%20%26%20State-Redis%20%2B%20Redis%20OM-DC382D.svg)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)

**دوستینو** یک ربات همسریابی و چت ناشناس تلگرامی به زبان فارسی است که با پایتون و کتابخانه Telethon پیاده‌سازی شده و از PostgreSQL (با SQLAlchemy و Alembic) و Redis (با Redis OM و `aioredlock`) برای مدیریت داده‌ها و وضعیت چت‌ها استفاده می‌کند.

---

## ✨ امکانات

- **جستجو و اتصال ناشناس:** اتصال تصادفی به کاربران ناشناس با فیلتر جنسیت (پسر، دختر، همه) و جستجوی هم‌سن، جلوگیری از اتصال مجدد به مخاطبان اخیر و انقضای خودکار صف انتظار از طریق رویدادهای Redis.
- **جستجوی پیشرفته و مکانی:** جستجو و مرتب‌سازی کاربران بر اساس جنسیت، استان و شهرهای ایران (`province_cities.json`)، بازه سنی، آخرین بازدید، افراد آنلاین و فاصله جغرافیایی GPS (با `geopy` و Nominatim).
- **چت آنلاین با قابلیت محافظت محتوا:** ارسال پیام، ریپلای، انتقال ری‌اکشن‌ها، حذف پیام از هر دو سمت (`/del`)، حذف تاریخچه چت (`/del_history_<id>`)، فعال/غیرفعال‌سازی محافظت چت خصوصی و مشاهده سریع پروفایل مخاطب.
- **لینک پیام ناشناس:** لینک اختصاصی ناشناس (`/start <code>` و `/instagram`) برای دریافت پیام‌های ناشناس، ذخیره امن در کانال واسط، ارسال اعلان خوانده شدن پیام و امکان پاسخ‌گویی.
- **پروفایل کاربری و تعاملات اجتماعی:** ثبت‌نام و ویرایش کامل پروفایل (جنسیت، سن، استان و شهر، نام، تصویر پروفایل، موقعیت GPS و نام کاربری اختصاصی)، لایک/دیس‌لایک، فالو/آنفالو، بلاک/آنبلاک، درخواست چت، پیام دایرکت و سیستم اطلاع‌رسانی آنلاین شدن یا اتمام چت مخاطب.
- **سیستم سکه و پرداخت با Telegram Stars:** هدیه عضویت، پاداش تکمیل پروفایل، سیستم دعوت دوستان (`/link` با Hashids) و خرید سکه با استفاده از ستاره تلگرام (`XTR`).
- **گزارش تخلف و حالت سکوت:** ارسال گزارش تخلف کاربران به کانال گزارش‌ها، تنظیم حالت سکوت (`/silent`) و بررسی عضویت اجباری در کانال‌ها.
- **پنل مدیریت (`/admin` و `/stats`):** مدیریت ادمین‌ها، مدیریت کانال‌های قفل‌شده، مسدود/رفع مسدودیت کاربران، مشاهده اطلاعات کاربر، ارسال پیام تکی و همگانی، تنظیم متون قوانین/راهنما/پاداش‌ها و مشاهده آمار ربات.

---

## 🧰 پشته فناوری

- **زبان برنامه‌نویسی:** Python (`>=3.13` در `pyproject.toml`؛ تصویر Docker از `python:3.11-slim` استفاده می‌کند)
- **کلاینت تلگرام:** [Telethon](https://docs.telethon.dev/) (`1.40.0`)
- **پایگاه داده و مایگریشن:** PostgreSQL (`psycopg2-binary`)، SQLAlchemy (`2.0.41`)، Alembic (`1.16.4`)
- **مدیریت وضعیت و صف چت:** Redis (`redis`, `redis-om`, `aioredlock`)
- **موقعیت‌یابی و تقویم:** `geopy` (Nominatim و محاسبه فاصله)، `jdatetime` / `jalali-core` (تاریخ شمسی)
- **اعتبارسنجی و ابزارها:** `pydantic`، `hashids`، `shortuuid`، `python-dotenv`

---

## 📁 ساختار پروژه

```text
dating-telegrambot/
├── .env.example                 # نمونه فایل متغیرهای محیطی
├── .python-version              # نسخه پایتون پروژه (3.13)
├── Dockerfile                   # فایل ساخت ایمیج داکر و اسکریپت اجرا
├── docker-compose.yml           # سرویس‌های ربات، PostgreSQL و Redis
├── kubernetes.yaml              # مانیفست ساده Deployment و Secret کوبرنتیز
├── kubernetes-deployment.yaml   # مانیفست کامل کوبرنتیز (Namespace, ConfigMap, Secret, PVC, Deployment)
├── pyproject.toml               # مشخصات پروژه و وابستگی‌ها (uv / PEP 621)
├── requirements.txt             # لیست وابستگی‌ها برای pip
├── uv.lock                      # فایل قفل وابستگی‌ها
└── bot/
    ├── alembic/                 # اسکریپت‌های مایگریشن پایگاه داده
    ├── alembic.ini              # تنظیمات Alembic
    ├── buttons/                 # دستورات ربات، دکمه‌های کیبورد، اینلاین و URL
    ├── functions/               # بررسی کاربر، فیلترهای Telethon، توابع GPS و مدیریت چت/مراحل در Redis
    ├── handlers/                # هندلرهای رویدادها (ثبت‌نام، چت، جستجو، پروفایل، پرداخت Stars، ادمین)
    ├── images/settings/         # تصاویر پیش‌فرض پروفایل (boy.png, girl.png) و بنر دعوت (referral.png)
    ├── models/                  # مدل‌های SQLAlchemy (کاربران، چت‌ها، تعاملات، کانال‌ها، تنظیمات، شهرها)
    ├── settings/                # پیکربندی، اتصال دیتابیس و داده‌های اولیه، کلاینت Telethon، متون فارسی و province_cities.json
    └── main.py                  # نقطه ورود اصلی برنامه
```

---

## 🚀 راه‌اندازی و نصب

### پیش‌نیازها

- Python 3.13+ (یا 3.11+ در صورت استفاده از `Dockerfile`)
- PostgreSQL
- Redis (با فعال‌سازی اعلان انقضای کلیدها مانند `notify-keyspace-events Ex` برای تشخیص پایان زمان جستجوی ناشناس)
- مقادیر `API_ID` و `API_HASH` از [my.telegram.org](https://my.telegram.org) و `BOT_TOKEN` از [@BotFather](https://t.me/BotFather)

### روش اول: اجرای محلی

1. **کلون کردن مخزن:**
   ```bash
   git clone https://github.com/Arbabpouri/dating-telegrambot.git
   cd dating-telegrambot
   ```

2. **ساخت محیط مجازی و نصب وابستگی‌ها:**
   با `uv`:
   ```bash
   uv sync
   ```
   یا با `pip`:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **تنظیم متغیرهای محیطی:**
   ```bash
   cp .env.example .env
   ```
   مقادیر مورد نیاز را در فایل `.env` وارد کنید (بخش [پیکربندی](#-پیکربندی) را ببینید).

4. **اجرای مایگریشن‌ها و استارت ربات:**
   > **نکته:** مسیرهای `./settings/province_cities.json` و `./images/settings/*` در کد نسبت به پوشه `bot/` خوانده می‌شوند؛ بنابراین دستورات زیر را از داخل پوشه `bot` اجرا کنید.
   ```bash
   cd bot
   alembic upgrade head
   python main.py
   ```

### روش دوم: اجرای با Docker Compose

1. فایل `.env` را از روی `.env.example` ایجاد و تکمیل کنید.
2. سرویس‌ها را بیلد و اجرا کنید:
   ```bash
   docker compose up -d --build
   ```
   اسکریپت راه‌اندازی داخل کانتینر به صورت خودکار `alembic upgrade head` را در `/app/bot` اجرا کرده و سپس `python /app/bot/main.py` را بالا می‌آورد.

### روش سوم: Kubernetes

دو فایل مانیفست در مخزن قرار دارد:
- `kubernetes.yaml` — شامل `Deployment` و `Secret` ساده.
- `kubernetes-deployment.yaml` — شامل `Namespace` (`doostino-bot`)، `ConfigMap`، `Secret`، `PersistentVolumeClaim` برای سشن و لاگ‌ها و `Deployment`.

---

## ⚙️ پیکربندی

متغیرهای محیطی تعریف‌شده در `.env.example` و `bot/settings/config.py`:

| متغیر | اجباری | مقدار پیش‌فرض | توضیحات |
| --- | :---: | --- | --- |
| `API_ID` | بله | — | شناسه API تلگرام |
| `API_HASH` | بله | — | هش API تلگرام |
| `BOT_TOKEN` | بله | — | توکن ربات از `@BotFather` |
| `BOT_USERNAME` | خیر | دریافت خودکار با `get_me()` | نام کاربری ربات |
| `BOT_NAME` | خیر | `🎭 دوستینو` | نام نمایشی ربات در پیام‌ها |
| `SESSION_NAME` | خیر | `/opt/<bot_id>` | مسیر فایل سشن Telethon |
| `DEFAULT_ADMINS_USER_ID` | خیر | `""` | آیدی عددی ادمین‌های اولیه (جداشده با ویرگول) |
| `CREATOR_USER_ID` | بله | — | آیدی عددی سازنده/مالک اصلی ربات |
| `SUPPORT_USERNAME` | خیر | `DoostinoSP` | نام کاربری پشتیبانی (بدون `@`) |
| `ADS_SUPPORTER` | خیر | `Doostino_Ad` | نام کاربری بخش تبلیغات |
| `DEFAULT_SUPPORT_CHANNEL_URL` | خیر | `t.me/` | لینک پیش‌فرض کانال پشتیبانی |
| `DEFAULT_ENTRY_PRIZE` | خیر | `3` | سکه هدیه ورود برای کاربران جدید |
| `PROFILE_COMPLETE_BONUS` | خیر | `5` | سکه هدیه تکمیل پروفایل |
| `DEFAULT_REFERRAL_BONUS` | خیر | `5` | سکه هدیه برای هر دعوت موفق |
| `MEDIA_CHANNEL` | بله | — | آیدی عددی کانال ذخیره تصاویر پروفایل |
| `ANONYMOUS_MEDIAS_CHANNEL` | بله | — | آیدی عددی کانال ذخیره پیام‌ها و مدیاهای ناشناس |
| `REPORT_CHANNEL` | بله | — | آیدی عددی کانال دریافت گزارش تخلفات |
| `ADVANCED_SEARCH_LOG_CHANNEL` | بله | — | آیدی عددی کانال ثبت گزارش جستجوهای پیشرفته |
| `REDIS_URL` | خیر | `127.0.0.1` (در `.env.example`: `redis`) | هاست Redis |
| `REDIS_PORT` | خیر | `6379` | پورت Redis |
| `REDIS_PASSWOARD` | خیر | `None` | رمز عبور Redis *(نام متغیر در کد و compose به همین شکل ثبت شده است)* |
| `POSTGRES_USER` | بله | — | نام کاربری PostgreSQL |
| `POSTGRES_PASSWORD` | بله | — | رمز عبور PostgreSQL |
| `POSTGRES_DB` | بله | — | نام دیتابیس PostgreSQL |
| `DB_HOST` | بله | `db` (در `.env.example`) | هاست PostgreSQL |
| `DB_PORT` | بله | `5432` | پورت PostgreSQL |

متغیرهای اختیاری بیشتر در `bot/settings/config.py`: `TEXT_LONG` (`3000`)، `DIRECT_CHAR_MAX` (`200`)، `AGE_MIN` (`13`)، `AGE_MAX` (`68`)، `NAME_LEN_CHAR` (`30`)، `CHAT_LEN_CHAR` (`200`)، `USERNAME_LIMIT_MIN` (`7`)، `USERNAME_LIMIT_MAX` (`12`)، `PROFILE_IMAGE_VOLUME_LIMIT` (`1024` کیلوبایت)، `ACC_CHAT_REQUSET_TIME_LIMIT` (`5` دقیقه)، `SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT` (`10`) و `SEND_GPS_HELP_URL`.

---

## 💻 نحوه استفاده

### اجرای ربات

```bash
cd bot
python main.py
```

در زمان اجرا، تابع `default_data()` ادمین‌های اولیه، تنظیمات پیش‌فرض ربات و لیست استان‌ها و شهرهای ایران را از `bot/settings/province_cities.json` در پایگاه داده ثبت کرده (همراه با دریافت مختصات جغرافیایی شهرها از Nominatim در صورت نبود) و سپس کلاینت Telethon را متصل می‌کند.

### دستورات ربات

| دستور | دسترسی | توضیح |
| --- | --- | --- |
| `/start` | کاربران | شروع یا راه‌اندازی مجدد ربات و نمایش منوی اصلی |
| `/start <code>` | کاربران | ارسال پیام ناشناس به کاربر یا ثبت‌نام با لینک دعوت |
| `/help` | کاربران | نمایش منوی راهنمای ربات (و دستورات جزئی `/help_*`) |
| `/rules` | کاربران | نمایش قوانین استفاده از ربات |
| `/silent` | کاربران | فعال‌سازی و تنظیم مدت زمان حالت سکوت |
| `/link` | کاربران | دریافت بنر و لینک اختصاصی دعوت دوستان |
| `/instagram` | کاربران | دریافت لینک پیام ناشناس مخصوص بیو و استوری اینستاگرام |
| `/user_<username>` | کاربران | مشاهده پروفایل کاربر مورد نظر |
| `/del` | کاربران | حذف دوطرفه پیام در حین چت با ریپلای روی آن |
| `/del_history_<id>` | کاربران | حذف یک گفتگو از تاریخچه چت‌های اخیر |
| `/admin` | ادمین‌ها | باز کردن پنل مدیریت (ادمین‌ها، کانال‌ها، کاربران، ارسال پیام و تنظیمات) |
| `/stats` | ادمین‌ها | مشاهده آمار ربات (با پشتیبانی از فیلتر زمانی مثل `/stats 24 h` یا `/stats 7 d`) |
