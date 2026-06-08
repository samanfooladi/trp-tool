# -*- coding: utf-8 -*-
"""VTR framework catalog (Vulnerability Test Report).

Derived from the official VTR guide (VTR_Guide_V3.7.docx), which follows the
OWASP Testing Guide v4 (OTG) structure: 13 vulnerability-test categories, each
made of OTG-* sub-tests. Modelled with the same requirement->bands shape as TRP
so the assessment UI and report generator can treat both frameworks uniformly.

Each VTR "requirement" is an OWASP test category; each band is an OTG sub-test.
"""

# (code, persian_name, [ (band_code, band_name), ... ])
_CATS = [
    ("VTR_INFO", "آزمون جمع‌آوری اطلاعات", [
        ("OTG-INFO-001", "افشای اطلاعات از طریق موتورهای جستجو"),
        ("OTG-INFO-002", "انگشت‌نگاری وب‌سرور"),
        ("OTG-INFO-003", "بررسی متادیتا و فایل‌های افشاکننده اطلاعات سرور"),
        ("OTG-INFO-004", "شمارش برنامه‌های کاربردی روی وب‌سرور"),
        ("OTG-INFO-005", "بررسی محتوای صفحات وب از نظر افشای اطلاعات"),
        ("OTG-INFO-006", "شناسایی نقاط ورودی برنامه"),
        ("OTG-INFO-007", "نقشه‌برداری از مسیرهای اجرای برنامه"),
        ("OTG-INFO-008", "انگشت‌نگاری چارچوب برنامه کاربردی"),
        ("OTG-INFO-009", "انگشت‌نگاری برنامه کاربردی وب"),
        ("OTG-INFO-010", "نقشه‌برداری از معماری برنامه"),
    ]),
    ("VTR_CONFIG", "آزمون مدیریت پیکربندی و استقرار", [
        ("OTG-CONFIG-001", "بررسی پیکربندی شبکه و زیرساخت"),
        ("OTG-CONFIG-002", "بررسی پیکربندی برنامه کاربردی"),
        ("OTG-CONFIG-003", "بررسی مدیریت فایل‌های پشتیبان و قدیمی"),
        ("OTG-CONFIG-004", "شمارش رابط‌ها و واسط‌های مدیریتی"),
        ("OTG-CONFIG-005", "بررسی متدهای HTTP"),
        ("OTG-CONFIG-006", "بررسی HTTP Strict Transport Security"),
        ("OTG-CONFIG-007", "بررسی سیاست cross-domain (RIA)"),
        ("OTG-CONFIG-008", "بررسی مجوز فایل‌ها"),
    ]),
    ("VTR_IDENT", "آزمون مدیریت هویت", [
        ("OTG-IDENT-001", "بررسی تعریف نقش‌ها"),
        ("OTG-IDENT-002", "بررسی فرآیند ثبت‌نام کاربر"),
        ("OTG-IDENT-003", "بررسی فرآیند تخصیص حساب کاربری"),
        ("OTG-IDENT-004", "شمارش حساب‌های کاربری (Account Enumeration)"),
        ("OTG-IDENT-005", "بررسی سیاست نام‌کاربری ضعیف یا قابل حدس"),
    ]),
    ("VTR_AUTHN", "آزمون احراز هویت", [
        ("OTG-AUTHN-001", "ارسال اطلاعات احراز هویت از کانال رمزنشده"),
        ("OTG-AUTHN-002", "بررسی قفل حساب و سیاست شکست احراز هویت"),
        ("OTG-AUTHN-003", "دور زدن طرح احراز هویت"),
        ("OTG-AUTHN-004", "بررسی مکانیزم به‌خاطر سپردن رمز عبور"),
        ("OTG-AUTHN-005", "بررسی نقاط ضعف کش مرورگر"),
        ("OTG-AUTHN-006", "بررسی سیاست رمز عبور ضعیف"),
        ("OTG-AUTHN-007", "بررسی سؤال/پاسخ امنیتی ضعیف"),
        ("OTG-AUTHN-008", "بررسی عملکرد بازنشانی و تغییر رمز عبور"),
        ("OTG-AUTHN-009", "بررسی احراز هویت در کانال جایگزین"),
        ("OTG-AUTHN-010", "بررسی استفاده از CAPTCHA"),
    ]),
    ("VTR_AUTHZ", "آزمون مجازشماری (Authorization)", [
        ("OTG-AUTHZ-001", "پیمایش دایرکتوری و دسترسی غیرمجاز به فایل"),
        ("OTG-AUTHZ-002", "دور زدن طرح مجوزدهی"),
        ("OTG-AUTHZ-003", "ارتقای سطح دسترسی (Privilege Escalation)"),
        ("OTG-AUTHZ-004", "ارجاع مستقیم ناامن به اشیا (IDOR)"),
    ]),
    ("VTR_SESS", "آزمون مدیریت نشست", [
        ("OTG-SESS-001", "بررسی طرح مدیریت نشست"),
        ("OTG-SESS-002", "بررسی ویژگی‌های کوکی"),
        ("OTG-SESS-003", "تثبیت نشست (Session Fixation)"),
        ("OTG-SESS-004", "بررسی متغیرهای نشست افشاشده"),
        ("OTG-SESS-005", "جعل درخواست بین‌سایتی (CSRF)"),
        ("OTG-SESS-006", "بررسی عملکرد خروج از سیستم (Logout)"),
        ("OTG-SESS-007", "بررسی انقضای زمانی نشست (Timeout)"),
        ("OTG-SESS-008", "بررسی session puzzling"),
    ]),
    ("VTR_INPVAL", "آزمون اعتبارسنجی ورودی", [
        ("OTG-INPVAL-001", "Reflected Cross Site Scripting"),
        ("OTG-INPVAL-002", "Stored Cross Site Scripting"),
        ("OTG-INPVAL-003", "دستکاری متدها (HTTP Verb Tampering)"),
        ("OTG-INPVAL-004", "آلودگی پارامتر HTTP"),
        ("OTG-INPVAL-005", "تزریق SQL"),
        ("OTG-INPVAL-006", "تزریق LDAP"),
        ("OTG-INPVAL-007", "تزریق ORM"),
        ("OTG-INPVAL-008", "تزریق XML"),
        ("OTG-INPVAL-009", "تزریق SSI"),
        ("OTG-INPVAL-010", "تزریق XPath"),
        ("OTG-INPVAL-011", "تزریق IMAP/SMTP"),
        ("OTG-INPVAL-012", "تزریق کد (Code Injection)"),
        ("OTG-INPVAL-013", "تزریق فرمان (Command Injection)"),
        ("OTG-INPVAL-014", "سرریز بافر (Buffer Overflow)"),
        ("OTG-INPVAL-015", "بررسی آسیب‌پذیری‌های incubated"),
        ("OTG-INPVAL-016", "تقسیم/قاچاق HTTP (Splitting/Smuggling)"),
    ]),
    ("VTR_ERR", "آزمون مدیریت خطاها", [
        ("OTG-ERR-001", "بررسی نشت اطلاعات از طریق کدهای خطا"),
        ("OTG-ERR-002", "بررسی نشت اطلاعات از stack trace"),
    ]),
    ("VTR_CRYPST", "آزمون رمزنگاری", [
        ("OTG-CRYPST-001", "ضعف پیکربندی TLS/SSL و cipher suite"),
        ("OTG-CRYPST-002", "بررسی padding oracle"),
        ("OTG-CRYPST-003", "ارسال اطلاعات حساس از کانال رمزنشده"),
    ]),
    ("VTR_BUSLOGIC", "آزمون منطق کسب‌وکار", [
        ("OTG-BUSLOGIC-001", "اعتبارسنجی داده‌های منطق کسب‌وکار"),
        ("OTG-BUSLOGIC-002", "امکان جعل درخواست (Forge Requests)"),
        ("OTG-BUSLOGIC-003", "بررسی کنترل یکپارچگی"),
        ("OTG-BUSLOGIC-004", "بررسی زمان‌بندی فرآیند"),
        ("OTG-BUSLOGIC-005", "محدودیت تعداد دفعات استفاده از یک کارکرد"),
        ("OTG-BUSLOGIC-006", "دور زدن گردش‌کار (Workflow)"),
        ("OTG-BUSLOGIC-007", "بررسی دفاع در برابر سوءاستفاده"),
        ("OTG-BUSLOGIC-008", "بارگذاری فایل از نوع غیرمنتظره"),
        ("OTG-BUSLOGIC-009", "بارگذاری فایل مخرب"),
    ]),
    ("VTR_CLIENT", "آزمون سمت کاربر (Client Side)", [
        ("OTG-CLIENT-001", "DOM Based Cross Site Scripting"),
        ("OTG-CLIENT-002", "اجرای کد جاوااسکریپت سمت کاربر"),
        ("OTG-CLIENT-003", "تزریق HTML سمت کاربر"),
        ("OTG-CLIENT-004", "هدایت مجدد URL سمت کاربر (Open Redirect)"),
        ("OTG-CLIENT-005", "تزریق CSS"),
        ("OTG-CLIENT-006", "دستکاری منابع سمت کاربر"),
        ("OTG-CLIENT-007", "اشتراک منابع میان‌مبدأ (CORS)"),
        ("OTG-CLIENT-008", "Cross Site Flashing"),
        ("OTG-CLIENT-009", "Clickjacking"),
        ("OTG-CLIENT-010", "WebSockets"),
        ("OTG-CLIENT-011", "بررسی Web Messaging"),
    ]),
    ("VTR_DESER", "آزمون Insecure Deserialization", [
        ("OTG-DESER-001", "بررسی امن بودن فرآیند Serialization/Deserialization"),
    ]),
    ("VTR_BAC", "آزمون Broken Access Control", [
        ("OTG-BAC-001", "بررسی کنترل دسترسی روی سامانه"),
    ]),
]

REQUIREMENTS = []
REQ_ITEMS = {}
REQ_HINTS = {}
for _i, (_code, _name, _bands) in enumerate(_CATS, start=1):
    REQUIREMENTS.append({"id": _i, "code": _code, "name": _name, "cat": "آزمون آسیب‌پذیری"})
    REQ_ITEMS[_code] = [b[1] for b in _bands]
    # band code shown as a lightweight hint so evaluators see the OTG reference
    REQ_HINTS[_code] = [f"شناسه آزمون: {b[0]}" for b in _bands]
