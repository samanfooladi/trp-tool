# سامانه مدیریت مستندات ارزیابی امنیتی — TRP / VTR

بازنویسی نسخه‌ی بتا (ابزار تک‌فایلِ مرورگری) به یک **اپلیکیشن وب کامل** با بک‌اند
**FastAPI + MySQL**، احراز هویت کاربران، نقش‌ها و خروجی مستقیم **Word**.

این مخزن، **سطل ۱ (MVP)** از Backlog انتهای سند SRS را پیاده‌سازی می‌کند.

> A full rebuild of the beta browser tool into a FastAPI + MySQL web app with
> user login, RBAC and direct Word output. Implements **Bucket 1 (MVP)** of the
> SRS backlog.

---

## چه چیزی نسبت به نسخه بتا تغییر کرد؟

| موضوع | نسخه بتا (`legacy/`) | نسخه MVP (این مخزن) |
|------|----------------------|----------------------|
| ذخیره‌سازی | فقط `localStorage` مرورگر | **MySQL** (رابطه‌ای، با تاریخچه) |
| دسترسی | باز کردن فایل و شروع کار | **ورود کاربر** (token-based) + نقش‌ها |
| خروجی | JSON ← اجرای دستی `.exe` | تولید مستقیم **Word** در سرور |
| ورودی/خروجی | فایل JSON | فقط فایل **Word (.docx)** |
| چارچوب‌ها | فقط TRP | **TRP و VTR** |

«ارزیاب‌ها دیگر با JSON سروکار ندارند» — گزارش TRP/VTR و BRP مستقیماً به صورت
`.docx` دانلود می‌شوند و سایر اسناد (ST و پشتیبان) به صورت `.docx` بارگذاری/دانلود
می‌شوند.

---

## معماری

```
backend/   FastAPI + SQLAlchemy + MySQL
  app/
    models.py        شرکت → سامانه → ارزیابی(TRP/VTR) → نتیجه‌ی الزام → بند
    security.py      هش رمز (bcrypt) + JWT
    deps.py          احراز هویت، RBAC، audit log
    data/            کاتالوگ الزامات TRP (۸۲) و VTR (OWASP) + متن پیش‌فرض
    wordgen/         تولید Word فارسی RTL + هایلایت قرمز Findingها + BRP
    routers/         auth, users, companies, systems, assessments,
                     results, evidence, documents, reports, search
frontend/  SPA ساده (Vanilla JS) که با API کار می‌کند — همان رابط RTL تیره
legacy/    نسخه بتای قبلی (برای مرجع)
```

## اجرا با Docker (ساده‌ترین راه)

```bash
docker compose up --build
# سپس مرورگر: http://localhost:8000
# ورود اولیه: admin / admin12345
```

## اجرای دستی (بدون Docker)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# یک MySQL در دسترس داشته باشید و .env را تنظیم کنید
cp .env.example .env          # و DATABASE_URL را ویرایش کنید

python -m app.seed            # ساخت جداول + کاربر admin
uvicorn app.main:app --reload --port 8000
# http://localhost:8000
```

> برای یک اجرای سریع بدون MySQL می‌توانید موقتاً از SQLite استفاده کنید:
> `export DATABASE_URL="sqlite:///./dev.db"` سپس `python -m app.seed`.

---

## نقش‌ها (RBAC)

| نقش | توضیح | دسترسی کلیدی |
|-----|-------|--------------|
| `admin` | مدیر سامانه | مدیریت کاربران + همه‌چیز |
| `assessor` | کارشناس بررسی | ساخت شرکت/سامانه/ارزیابی، ثبت نتایج، آپلود شواهد |
| `reviewer` | تأییدکننده | بررسی و تأیید/برگشت گردش‌کار |
| `qa_lead` | مسئول کیفیت | ویرایش متن اسناد و الزامات، نهایی‌سازی، گزارش |

کاربران توسط **admin** ساخته می‌شوند (بدون ثبت‌نام آزاد).

## گردش‌کار

`ثبت (draft) → بررسی (review) → اصلاح (correction) → تأیید (approved) → نهایی‌سازی (finalized)`

پس از نهایی‌سازی، ارزیابی قفل شده و قابل ویرایش نیست.

---

## نگاشت به Backlog سطل ۱ (MVP)

- [x] احراز هویت و لاگین (token-based) — بدون SSO/Jira
- [x] نقش‌های پایه با RBAC (Admin, Assessor, Reviewer, QA Lead)
- [x] مدل اصلی: شرکت ← سامانه ← وضعیت
- [x] لیست الزامات TRP و VTR (طبق چارچوب)
- [x] وضعیت در سطح هر بند: بررسی‌نشده / قبول / Finding / N-A
- [x] فیلتر الزامات بر اساس وضعیت + جستجوی ساده
- [x] متن Default خودکار قابل ویرایش بر اساس وضعیت
- [x] تولید Word فارسی RTL + هایلایت قرمز روی Findingها
- [x] خروجی BRP جداگانه (فقط Findingها)
- [x] راهنمای هر الزام/بند
- [x] امنیت پایه: هش رمز، اعتبارسنجی سمت سرور، آپلود امن فایل، audit log
- [x] گردش‌کار پایه: ثبت → بررسی → اصلاح → تأیید → نهایی‌سازی

موارد سطل ۲ و ۳ (کامنت‌ها، نسخه‌بندی، داشبورد KPI، ادغام ST، SSO/Jira، ISO 17025)
طبق «قانون طلایی مدیریت Scope» در این نسخه پیاده‌سازی نشده‌اند.

## مستندات API

پس از اجرا: `http://localhost:8000/docs` (Swagger UI).
