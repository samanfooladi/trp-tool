// ═══════════════════════════════════════════════════════════════════════
//  trp-tool.js  —  نسخه نهایی یکپارچه
//  شامل: localStorage، خروجی JSON برای Word، و تمام امکانات قبلی
// ═══════════════════════════════════════════════════════════════════════

const REQ_ITEMS={
  "FAU_GEN.1.1":["ورود و خروج کاربر","خواندن اطلاعات از رکوردهای لاگ","تمامی‌تغییرات در پیکربندی لاگ","عملیات انجام شده به دلیل سرریز حافظه لاگ از حد آستانه","تمام کاربردهای سازوکار احرازهویت","تلاش موفق و ناموفق هر کلمه‌عبور آزمون شده توسط محصول","شکست و موفقیت انقیاد مشخصه‌های امنیتی کاربر به موجودیت فعال","تمامی‌تغییرات بر روی مقادیر مشخصه‌های امنیتی","تمامی‌درخواست‌های (موفق و ناموفق) برای اجرای عملیات بر روی یک موجودیت غیرفعال محصول","تمامی‌تلاش‌ها برای واردکردن داده‌های کاربری","همه تلاش‌ها برای خارج کردن اطلاعات از محصول","تمامی‌تغییرات در رفتارهای توابع کارکردی محصول","استفاده از کارکردهای مدیریتی","تغییرات در گروه کاربران","شکست در کارکردهای امنیتی محصول","تلاش موفق یا ناموفق برای برقراری نشست","عدم ایجاد نشست به دلیل محدودیت نشست‌های هم‌زمان (حداقل)","خاتمه دادن به یک نشست غیرفعال توسط سازوکار قفل نشست"],
  "FAU_GEN.1.2":["تاریخ و زمان رویداد","نوع رویداد","هویت ایجادکننده رویداد","آدرس IP ایجادکننده رویداد","نتیجه رویداد"],
  "FAU_SAR.1.2":["عدم وجود داده نامفهوم در رکوردها","عدم وجود فیلدهای نامرتبط","وجود داده معتبر و مناسب در هر فیلد"],
  "FAU_SAR.3.1":["هویت موجودیت فعال","نوع حساب کاربری","تاریخ/زمان","روش اتصال کاربر","نوع رخداد","مکان رویداد"],
  "FAU_STG.3.1":["استفاده از یک کانال ارتباطی","ارسال پیام","از طریق واسط کاربرمجاز"],
  "FAU_STG.4.1":["نادیده گرفتن رویدادهای ممیزی","ذخیره‌سازی محدود رویدادهای ممیزی (آن‌هایی که توسط ممیزی انتخابی مشخص شده‌اند)","بازنویسی روی قدیمی‌ترین رکوردهای ممیزی ذخیره شده"],
  "FCS_COP.1.1(1)":["الگوریتم‌های رمزنگاری متقارن (AES)","الگوریتم‌های درهم‌ساز (SHA)","الگوریتم‌های مبادله کلید","الگوریتم‌های امضاء دیجیتال"],
  "FCS_COP.1.1(2)":["الگوریتم‌های رمزنگاری متقارن (AES)","الگوریتم‌های درهم‌ساز (SHA)","الگوریتم‌های مبادله کلید","الگوریتم‌های امضاء دیجیتال"],
  "FCS_CKM.4.1":["الگوریتم‌های امضاء دیجیتال برای از بین بردن کلید"],
  "FCS_COP.1.1(3)":["الگوریتم‌های امضاء دیجیتال"],
  "FCS_COP.1.1(4)":["الگوریتم‌های امضاء دیجیتال"],
  "FCS_HTTPS_EXT.1.3":["اتصال را برقرار نکند","برای برقراری اتصال درخواست مجوز کند"],
  "FCS_TLSC_EXT.1.3":["ارتباط را برقرار نکند","برای برقراری ارتباط درخواست مجوز کند"],
  "FCS_TLSC_EXT.1.4":["هیچ منحنی دیگری پشتیبانی نشود"],
  "FCS_TLSS_EXT.1.3":["استفاده از پارامترهای مناسب","پارامترهای دیفی-هلمن با اندازه کلید 2048 یا 3072"],
  "FDP_ACC.1.1":["موجودیت فعال (مدیرسیستم، کاربرعادی، ...)","موجودیت غیرفعال (رکوردها، مستندات و فراداده‌ها، داده‌های کاربری)","عملیات (ایجاد موجودیت غیرفعال، حذف موجودیت غیرفعال، ویرایش، مشاهده)"],
  "FDP_ACF.1.1":["هویت کاربر","نقش‌ها و مجوزهای کاربرمجاز","اطلاعات نشست کاربر و پارامترهایی که با درخواست ارسال می‌شوند"],
  "FDP_ACF.1.3":["کاربران با مجوز مدیرسیستم: به رکوردهای موردنیاز دسترسی دارند","کاربران غیرمجاز: بدون نیاز به فرآیند احرازهویت، تنها به محتوای عمومی دسترسی دارند"],
  "FDP_ACF.1.4":["تجاوز چندین نشست آغاز شده با نام کاربری مشابه از حد مجاز"],
  "FDP_ITC.2.2":["نوع داده","حجم و اندازه","فرمت","تعداد دفعات"],
  "FDP_ETC.2.1":["نوع داده","حجم و اندازه","فرمت"],
  "FDP_ETC.2.4":["مدیرسیستم باید خروج رکوردها را محدود نماید بطوریکه نقش‌های غیرمجاز نتوانند اطلاعات را صادر کنند"],
  "FDP_SDI.2.1":["نگهداری درهم شده (Hash) داده‌های کاربری ذخیره شده"],
  "FDP_SDI.2.2":["ایجاد هشدار/خطا برای نقش‌های مجاز","تصحیح داده براساس مقادیر قبل"],
  "FIA_AFL.1.1":["یک عدد مثبت ثابت","یک عدد مثبت قابل تنظیم توسط مدیر","یک بازه‌ی قابل قبولی از مقادیر"],
  "FIA_AFL.1.2":["غیرفعال کردن حساب کاربری بر اساس مدت زمان معین (فعال‌سازی خودکار)","غیرفعال کردن حساب کاربری براساس مدت زمان معین (فعال‌سازی توسط مدیر)","استفاده از سازوکارهایی مانند کدهای CAPTCHA"],
  "FIA_ATD.1.1":["شناسه کاربر","روش احرازهویت مورد استفاده","داده‌های احرازهویت","وضعیت حساب کاربری (فعال، غیرفعال، بلوکه شده)","نقش کاربر"],
  "FIA_PMG_EXT.1.1":["استفاده از حروف کوچک","استفاده از حروف بزرگ","استفاده از اعداد","استفاده از کاراکترهای خاص (@، #، $، ...)","حداقل طول ۸ یا بیشتر (قابل تنظیم)"],
  "FIA_UAU.5.1":["نام‌کاربری و کلمه‌عبور","امضاء دیجیتال","احرازهویت دو فاکتوری (2FA)"],
  "FIA_USB.1.1":["شناسه کاربر","نقش‌ها و مجموعه دسترسی‌های کاربر به قسمت‌های مختلف سیستم","جزئیات واسط کلاینت","پیشینه احرازهویت (جزئیات تلاش برای احرازهویت موفق و ناموفق)"],
  "FIA_USB.1.2":["از بین رفتن اعتبار نشست‌های قبلی هنگام برقراری یک نشست جدید","به‌روزرسانی اطلاعات پیشینه احرازهویت"],
  "FIA_USB.1.3":["هیچ تغییری در طول نشست فعال مجاز نمی‌باشد"],
  "FMT_MOF.1.1":["تعیین و تغییر رفتار توابع","غیرفعال نمودن توابع","فعال نمودن توابع"],
  "FMT_MSA.1.1":["پرس و جو از مشخصات امنیتی","تغییر مشخصات امنیتی","تغییر پیش‌فرض مشخصات امنیتی"],
  "FMT_MTD.1.1":["تغییر پیش‌فرض داده‌های TSF","حذف نمودن","پرس‌وجو","مقداردهی","ایجاد","مشاهده"],
  "FPT_TDC.1.1":["داده‌های احرازهویت","کلید","امضای دیجیتال","داده‌های ممیزی"],
  "FPT_STM.1.1":["گرفتن مهرهای زمانی از سرور NTP","تنظیم مهرهای زمانی از طریق اینترنت","تنظیم مهرهای زمانی به صورت پیش‌فرض (معتبر و عدم امکان دستکاری)"],
  "FPT_TUD_EXT.1.2":["به‌روزرسانی دستی","جستجوی خودکار به‌روزرسانی‌ها","به‌روزرسانی‌های خودکار","به‌روزرسانی دستی بعد از اطمینان از امنیت وصله"],
  "FPT_TUD_EXT.1.3":["امضاء دیجیتال","درهم‌ساز منتشرشده"],
  "FRU_FLT.1.1":["شکست نرم‌افزاری و انواع دیگر شکست‌ها"],
  "FTA_TAH.1.1":["زمان آخرین ورود موفق"],
  "FTA_TAH.1.2":["زمان آخرین تلاش ناموفق"],
  "FTA_TSE.1.1":["مکان (آدرس IP)","شماره پورت","زمان"]
};

const REQ_HINTS={"FAU_GEN.1.1": ["لاگ ورود و خروج کاربر به سامانه باید ثبت شود", "هنگام مشاهده جدول لاگ ها توسط کاربر باید لاگ مربوط به این مشاهده در جدول ثبت شود.", "با تغییر تنظیمات مربوط به بخش لاگ مانند تنظیمات مربوط به حدآستانه و.. لاگ آن در سامانه ثبت شود", "بعد از پر شدن حافظه لاگ با توجه سیاست سامانه مانند حذف کردن لاگ های قدیمی تر (مطابق با سند st سامانه) لاگ مربوط به عملیات ثبت شود.", "لاگ ورود و خروج کاربر به سامانه باید ثبت شود", "لاگ تلاش موفق و ناموفق (کلمه عبور اشتباه) ورود برای کاربر تعریف‌شده و همچنین کاربر تعریف‌نشده‌ای در سامانه ثبت شود", "با تغییر مشخصات امنیتی مربوط به موجودیت فعال مانند مدت زمان قفل حساب کاربری لاگ آن ثبت شود", "با تغییر مشخصات امنیتی سامانه مانند حداقل طول پسورد و... لاگ آن در سامانه ثبت شود", "ایجاد نقش یا تغییر در دسترسی های نقش باید لاگ آن ثبت شود", "در زمان آپلود فایل در سامانه باید لاگ آن به درستی ثبت شود", "در زمان دانلود فایل در سامانه باید لاگ آن به درستی ثبت شود", "با تغییر توابع کارکردی مانند بخش های مختلف بخش تنظیمات سامانه باید لاگ آن به درستی ثبت شود", "لاگ کارکردهای مدیریتی مانند ایجاد، حذف، ویرایش کاربر و .. باید ثبت شود", "در صورت وجود گروه کاربری در سامانه با ایجاد یا اضافه کردن کاربر به گروه مربوطه لاگ آن باید ثبت شود", "با توجه به اینکه در الزام 46 بررسی می شود که سامانه فاقد شکست امنیتی باشد در نتیجه این مورد همواره مصداق ندارد.", "در زمان ورود با اشتباه زدن پسورد باید لاگ ورود ناموفق کاربر ثبت شود و همچنین ورود موفق وی", "در صورت عدم امکان ایجاد نشست به دلیل محدودیت نشست همزمان و یا خارج شدن از سامانه باید لاگ آن در سامانه ثبت شود.", "بعد از اینکه برای مدتی کاربر در سامانه فعالیت نداشته باشد و نشست وی منقضی شود کاربر به صفحه لاگین منتقل می شود. در این زمان باید لاگ خروج کاربر به دلیل session timeout ثبت شود."], "FAU_GEN.1.2": ["در قسمت لاگ ها باید در یک ستون", "در قسمت لاگ ها باید در یک ستون جداگانه نوع رویداد به این معنی که رویداد مربوط به کدام فعالیت امنیتی یا سیستمی بوده است نمایش داده شود.", "در قسمت لاگ ها باید در یک ستون جداگانه نام کاربری کاربر ایجاد کننده رویداد ها وجود داشته باشد", "در قسمت لاگ ها باید در یک ستون جداگانه آدرس", null, "در قسمت لاگ ها باید در یک ستون جداگانه نتیجه رویداد ها(موفق یا ناموفق) بودن رویداد وجود داشته باشد"], "FAU_SAR.1.1": [null, "حداقل سه تصویر) تاکید این الزام بر دسترسی کاربر مجاز به لاگ است."], "FAU_SAR.1.2": ["ستون) نامرتبط ، خالی و سایر داده های نامعتبر در جدول لاگ ها نمایش داده"], "FAU_STG.4.1": [null, null, "ثبت تصویر برای درج لاگ‌های مهم و عدم درج لاگ برای اقدام غیرضروری) روی لاگ‌های قدیمی‌تر لاگ جدید را بازنویسی کند. (درج تصویر از جدول لاگ که بازنویسی را نشان دهد) سرویس را متوقف کند تا ادمین حافظه لاگ را تخلیه نماید. (درج تصویر از پیام مناسب در خصوص توقف سرویس و دلیل آن", null, null], "FCS_COP.1.1(1)": ["درج تصویر از هش پسورد به همراه وجود مقدار", null, null], "FCS_COP.1.1(2)": ["درج تصویر از هش پسورد به همراه وجود مقدار", null], "FCS_COP.1.1(3)": [null, "۲) (الزام ۱ کلاس رمزنگاری) ارجاع دهید.", null], "FCS_TLSS_EXT.1.1": [null, null, null, null, null, null, null, "هایلایت) بر روی مجموعه رمز را به همراه توضیحات را در گزارش قرار دهید"], "FDP_ACC.1.1": ["از نام کاربری کاربر لاگین شده در سامانه عکس گذاشته شود.", "مجوز و سطح دسترسی کاربر", "عکسی از درخواست لاگین به سامانه از ابزار", null], "FDP_ACF.1.1": ["از نام کاربری کاربر لاگین شده در سامانه عکس گذاشته شود.", "مجوز و سطح دسترسی کاربر", "عکسی از درخواست لاگین به سامانه از ابزار", null], "FDP_ITC.2.2": [null, null, "در مورد پسوندهای دیگر نیز این آزمون را انجام دهید.) برای اقدامات انجام شده از هر مرحله یک تصویر درج کنید و توضیحات لازم را اضافه نمایید."], "FDP_SDI.2.2": [null, "الزام 10 کلاس حفاظت از داده) ارجاع دهید.", null, null, "این تصویر را در نتایج الزام اول مربوط به لاگ نیز ثبت کنید"], "FIA_ATD.1.1": [null, null, null, "نام کاربری،تاریخ آخرین تغییر رمز عبور،تعداد دفعات لاگین اشتباه) را مشخص کند.", "فعال، غیرفعال، بلوکه شده و غیره) را دارا می باشد.", null], "FIA_PMG_EXT.1.1": [null, null, "1", "1", "1", "!", "1", null, null], "FIA_UAU.1.2": [null, "[این اقدام را حداقل بر روی ۴ فرم محصول بررسی کنید", null, null, "این اقدام را برای کارکردهایی نظیر [تغییر کلمه‌عبور، فعال و غیرفعال کردن کاربر و ایجاد کاربر جدید و ثبت یک نمونه از اطلاعات", null], "FIA_UAU.5.2": [null, "[لازم به ذکر بوده تمامی روش های احراز هویت دو عاملی باید با به", null, null], "FMT_MOF.1.1": [null, "دو تصویر از کاربر قبل و بعد از دریافت دسترسی مدیریتی گذاشته شود", "نحوه غیر فعال سازی کاربر نشان داده شود و همچنین باید مشخص شود که کاربر بعد از غیرفعال شدن امکان لاگین در سامانه را ندارد", "نحوه فعال نمودن کاربر نشان داده شود"], "FMT_MSA.1.1": [null, "الزام ۱ کلاس مدیریت ا منیت", "الزام ۱ کلاس حفاظت از داده", "الزام ۲ کلاس حفاظت از داده", "الزام ۳ کلاس حفاظت از داده", null, "الزام ۴ کلاس حفاظت از داده", null, "الزام ۶ کلاس حفاظت از داده", null, "الزام ۹ کلاس حفاظت از داده"], "FMT_MTD.1.1": [null, null, null, "الزام ۱ کلاس مدیریت ا منیت", "الزام ۱ کلاس حفاظت از داده", "الزام ۲ کلاس حفاظت از داده", "الزام ۳ کلاس حفاظت از داده", null, "الزام ۴ کلاس حفاظت از داده", null, "الزام ۶ کلاس حفاظت از داده", null, "الزام ۹ کلاس حفاظت از داده", null, "[الزام چهارم از کلاس مدیریت امنیت سند چک‌لیست الزامات امنیتی", null, "حذف، ویرایش، اضافه) گروهی از کاربران با مجوز دسترسی برای خواندن اطلاعات رکوردهای ممیزی", null, "حذف، ویرایش، اضافه) در زمان خرابی ذخیره‌سازی ممیزی", null, null, null, null, null, null, null, null, null, null, null, null, null, null, "مانند اختصاص آدرس", null, null, null, null, null, null, null, null, null, null, null, "الزام ۳ کلاس ممیزی) و", null], "FMT_SMF.1.1": [null, null, "الزام ۳ کلاس ممیزی) و", null, null, null, null, null, "الزام شماره ۷ کلاس دسترسی به محصول) بررسی شده است.", null, "الزام ۷ کلاس ممیزی) و", null, "الزام ۸ کلاس ممیزی ) بررسی شده است.", null, "الزام شماره ۷", null, null, "الزام ۱۱ کلاس حفاظت از داده) بررسی شده است.", null, "الزام ۱ کلاس احرازهویت) و", "الزام ۲ کلاس احرازهویت) بررسی شده است.", null, "الزام ۱ کلاس احرازهویت) بررسی شده است.", null, "الزام ۲ کلاس احرازهویت) بررسی شده است.", null, "الزام ۴ کلاس احرازهویت) بررسی شده است.", null, null, null, "الزام۶ کلاس احرازهویت", "الزام ۶ کلاس احراز هویت) بررسی شده است.", null, "الزام ۵ کلاس احرازهویت) و", "الزام ۶ کلاس احرازهویت) مورد بررسی قرارگرفته است.", null, "الزام ۶ کلاس احرازهویت) بررسی شده است.", null, null, null, null, "الزام شماره ۷ کلاس دسترسی به محصول) بررسی شده است.", null, null, null, "الزام ۵ کلاس مدیریت امنیت) و الزام", "الزام ۶ کلاس مدیریت امنیت) بررسی شده است.", null, "الزام۱", null, null, "الزام شماره۲ کلاس کانال‌ها/مسیرهای مورد اعتماد) بررسی شده است.", null, "الزام ۲ دسترسی به محصول) و الزام", "الزام ۳ دسترسی به محصول) بررسی شده است.", null, "الزام ۲ دسترسی به محصول) بررسی شده است.", null, "الزام ۲ دسترسی به محصول) بررسی شده است."], "FPT_FLS.1.1": [null, null, null, "[الزام دوم از کلاس حفاظت از توابع امنیتی الزام", null, null, null], "FPT_TUD_EXT.1.2": ["[سند", null, null], "FRU_FLT.1.1": [null, null, "به‌همراه حداقل یک نمونه پیام خطا"], "FTP_TRP.1.2": [null, "الزام شماره 1- کلاس کانال‌ها/مسیرهای مورد اعتماد) ارجاع داده شود.", null], "FTP_TRP.1.3": [null, "الزام شماره 1- کلاس کانال‌ها/مسیرهای مورد اعتماد) ارجاع دهید.", null]};


const REQUIREMENTS=[
  {id:1,code:"FAU_GEN.1.1",name:"تولید داده‌های حسابرسی - سطح ۱",cat:"حسابرسی"},
  {id:2,code:"FAU_GEN.1.2",name:"تولید داده‌های حسابرسی - سطح ۲",cat:"حسابرسی"},
  {id:3,code:"FAU_GEN.2.1",name:"ثبت هویت کاربر در حسابرسی",cat:"حسابرسی"},
  {id:4,code:"FAU_SAR.1.1",name:"بازبینی حسابرسی - سطح ۱",cat:"حسابرسی"},
  {id:5,code:"FAU_SAR.1.2",name:"بازبینی حسابرسی - سطح ۲",cat:"حسابرسی"},
  {id:6,code:"FAU_SAR.2.1",name:"محدودیت دسترسی بازبینی حسابرسی",cat:"حسابرسی"},
  {id:7,code:"FAU_SAR.3.1",name:"بازبینی قابل انتخاب حسابرسی",cat:"حسابرسی"},
  {id:8,code:"FAU_SEL.1.1",name:"انتخاب رویدادهای حسابرسی",cat:"حسابرسی"},
  {id:9,code:"FAU_STG.1.1",name:"ذخیره‌سازی داده‌های حسابرسی - سطح ۱",cat:"حسابرسی"},
  {id:10,code:"FAU_STG.1.2",name:"ذخیره‌سازی داده‌های حسابرسی - سطح ۲",cat:"حسابرسی"},
  {id:11,code:"FAU_STG.3.1",name:"اقدام در هنگام پر شدن فضای حسابرسی",cat:"حسابرسی"},
  {id:12,code:"FAU_STG.4.1",name:"جلوگیری از دست دادن داده حسابرسی",cat:"حسابرسی"},
  {id:13,code:"FCS_COP.1.1(1)",name:"عملیات رمزنگاری (۱)",cat:"رمزنگاری"},
  {id:14,code:"FCS_COP.1.1(2)",name:"عملیات رمزنگاری (۲)",cat:"رمزنگاری"},
  {id:63,code:"FCS_CKM.1.1",name:"تولید کلید رمزنگاری",cat:"رمزنگاری"},
  {id:64,code:"FCS_CKM.4.1",name:"از بین بردن کلید رمزنگاری",cat:"رمزنگاری"},
  {id:65,code:"FCS_COP.1.1(3)",name:"عملیات رمزنگاری (۳)",cat:"رمزنگاری"},
  {id:66,code:"FCS_COP.1.1(4)",name:"عملیات رمزنگاری (۴)",cat:"رمزنگاری"},
  {id:67,code:"FCS_HTTPS_EXT.1.1",name:"پروتکل HTTPS - سطح ۱",cat:"رمزنگاری"},
  {id:68,code:"FCS_HTTPS_EXT.1.2",name:"پروتکل HTTPS - سطح ۲",cat:"رمزنگاری"},
  {id:69,code:"FCS_HTTPS_EXT.1.3",name:"پروتکل HTTPS - سطح ۳",cat:"رمزنگاری"},
  {id:70,code:"FCS_TLSC_EXT.1.1",name:"TLS Client - سطح ۱",cat:"رمزنگاری"},
  {id:71,code:"FCS_TLSC_EXT.1.2",name:"TLS Client - سطح ۲",cat:"رمزنگاری"},
  {id:72,code:"FCS_TLSC_EXT.1.3",name:"TLS Client - سطح ۳",cat:"رمزنگاری"},
  {id:73,code:"FCS_TLSC_EXT.1.4",name:"TLS Client - سطح ۴",cat:"رمزنگاری"},
  {id:74,code:"FCS_TLSS_EXT.1.1",name:"TLS Server - سطح ۱",cat:"رمزنگاری"},
  {id:75,code:"FCS_TLSS_EXT.1.2",name:"TLS Server - سطح ۲",cat:"رمزنگاری"},
  {id:76,code:"FCS_TLSS_EXT.1.3",name:"TLS Server - سطح ۳",cat:"رمزنگاری"},
  {id:77,code:"FCS_TLSS_EXT.2.4",name:"TLS Server / X.509 - سطح ۴",cat:"رمزنگاری"},
  {id:78,code:"FCS_TLSS_EXT.2.5",name:"TLS Server / X.509 - سطح ۵",cat:"رمزنگاری"},
  {id:79,code:"FCS_TLSS_EXT.2.6",name:"TLS Server - سطح ۶",cat:"رمزنگاری"},
  {id:15,code:"FDP_ACC.1.1",name:"سیاست کنترل دسترسی",cat:"حفاظت داده"},
  {id:16,code:"FDP_ACF.1.1",name:"توابع کنترل دسترسی - سطح ۱",cat:"حفاظت داده"},
  {id:17,code:"FDP_ACF.1.2",name:"توابع کنترل دسترسی - سطح ۲",cat:"حفاظت داده"},
  {id:18,code:"FDP_ACF.1.3",name:"توابع کنترل دسترسی - سطح ۳",cat:"حفاظت داده"},
  {id:19,code:"FDP_ACF.1.4",name:"توابع کنترل دسترسی - سطح ۴",cat:"حفاظت داده"},
  {id:20,code:"FDP_RIP.2.1",name:"حفاظت اطلاعات باقیمانده",cat:"حفاظت داده"},
  {id:21,code:"FDP_ITC.2.1",name:"واردسازی داده از خارج TSF - سطح ۱",cat:"حفاظت داده"},
  {id:22,code:"FDP_ITC.2.2",name:"واردسازی داده از خارج TSF - سطح ۲",cat:"حفاظت داده"},
  {id:23,code:"FDP_ITC.2.3",name:"واردسازی داده از خارج TSF - سطح ۳",cat:"حفاظت داده"},
  {id:24,code:"FDP_ETC.2.1",name:"صادرسازی داده به خارج TSF - سطح ۱",cat:"حفاظت داده"},
  {id:25,code:"FDP_ETC.2.2",name:"صادرسازی داده به خارج TSF - سطح ۲",cat:"حفاظت داده"},
  {id:26,code:"FDP_ETC.2.4",name:"صادرسازی داده به خارج TSF - سطح ۴",cat:"حفاظت داده"},
  {id:27,code:"FDP_SDI.2.1",name:"یکپارچگی داده‌های ذخیره‌شده - سطح ۱",cat:"حفاظت داده"},
  {id:28,code:"FDP_SDI.2.2",name:"یکپارچگی داده‌های ذخیره‌شده - سطح ۲",cat:"حفاظت داده"},
  {id:29,code:"FIA_AFL.1.1",name:"مدیریت شکست احراز هویت - سطح ۱",cat:"احراز هویت"},
  {id:30,code:"FIA_AFL.1.2",name:"مدیریت شکست احراز هویت - سطح ۲",cat:"احراز هویت"},
  {id:31,code:"FIA_ATD.1.1",name:"تعریف مشخصات کاربر",cat:"احراز هویت"},
  {id:32,code:"FIA_PMG_EXT.1.1",name:"مدیریت رمز عبور",cat:"احراز هویت"},
  {id:33,code:"FIA_UAU.1.1",name:"احراز هویت کاربر - سطح ۱",cat:"احراز هویت"},
  {id:34,code:"FIA_UAU.1.2",name:"احراز هویت کاربر - سطح ۲",cat:"احراز هویت"},
  {id:35,code:"FIA_UAU.5.1",name:"احراز هویت چندگانه - سطح ۱",cat:"احراز هویت"},
  {id:36,code:"FIA_UAU.5.2",name:"احراز هویت چندگانه - سطح ۲",cat:"احراز هویت"},
  {id:37,code:"FIA_USB.1.1",name:"ارتباط کاربر-موضوع - سطح ۱",cat:"احراز هویت"},
  {id:38,code:"FIA_USB.1.2",name:"ارتباط کاربر-موضوع - سطح ۲",cat:"احراز هویت"},
  {id:39,code:"FIA_USB.1.3",name:"ارتباط کاربر-موضوع - سطح ۳",cat:"احراز هویت"},
  {id:80,code:"FIA_X509_EXT.1.1/Rev",name:"اعتبارسنجی گواهی X.509 (Rev) - سطح ۱",cat:"احراز هویت"},
  {id:81,code:"FIA_X509_EXT.1.2/Rev",name:"اعتبارسنجی گواهی X.509 (Rev) - سطح ۲",cat:"احراز هویت"},
  {id:82,code:"FIA_X509_EXT.2.1/Rev",name:"استفاده از گواهی X.509 (Rev)",cat:"احراز هویت"},
  {id:40,code:"FMT_MOF.1.1",name:"مدیریت توابع TSF",cat:"مدیریت امنیت"},
  {id:41,code:"FMT_MSA.1.1",name:"مدیریت مشخصات امنیتی",cat:"مدیریت امنیت"},
  {id:42,code:"FMT_MTD.1.1",name:"مدیریت داده‌های TSF",cat:"مدیریت امنیت"},
  {id:43,code:"FMT_SMF.1.1",name:"مشخصات توابع مدیریتی",cat:"مدیریت امنیت"},
  {id:44,code:"FMT_SMR.1.1",name:"نقش‌های مدیریتی امنیت - سطح ۱",cat:"مدیریت امنیت"},
  {id:45,code:"FMT_SMR.1.2",name:"نقش‌های مدیریتی امنیت - سطح ۲",cat:"مدیریت امنیت"},
  {id:46,code:"FPT_FLS.1.1",name:"حفظ وضعیت امن در خرابی",cat:"حفاظت TSF"},
  {id:47,code:"FPT_ITT.1.1",name:"حفاظت داده TSF در انتقال داخلی",cat:"حفاظت TSF"},
  {id:48,code:"FPT_TDC.1.1",name:"یکپارچگی داده TSF بین TSF",cat:"حفاظت TSF"},
  {id:49,code:"FPT_STM.1.1",name:"مهر زمانی قابل اعتماد",cat:"حفاظت TSF"},
  {id:50,code:"FPT_TUD_EXT.1.2",name:"به‌روزرسانی نرم‌افزار - سطح ۲",cat:"حفاظت TSF"},
  {id:51,code:"FPT_TUD_EXT.1.3",name:"به‌روزرسانی نرم‌افزار - سطح ۳",cat:"حفاظت TSF"},
  {id:52,code:"FRU_FLT.1.1",name:"تحمل‌پذیری خطا",cat:"منابع"},
  {id:53,code:"FTA_MCS.1.1",name:"محدودیت جلسات همزمان",cat:"دسترسی TSF"},
  {id:54,code:"FTA_SSL.3.1",name:"قفل‌شدن جلسه - سطح ۳",cat:"دسترسی TSF"},
  {id:55,code:"FTA_SSL.4.1",name:"قفل‌شدن جلسه - سطح ۴",cat:"دسترسی TSF"},
  {id:56,code:"FTA_TAH.1.1",name:"تاریخچه دسترسی TSF - سطح ۱",cat:"دسترسی TSF"},
  {id:57,code:"FTA_TAH.1.2",name:"تاریخچه دسترسی TSF - سطح ۲",cat:"دسترسی TSF"},
  {id:58,code:"FTA_TAH.1.3",name:"تاریخچه دسترسی TSF - سطح ۳",cat:"دسترسی TSF"},
  {id:59,code:"FTA_TSE.1.1",name:"ایجاد جلسه TSF",cat:"دسترسی TSF"},
  {id:60,code:"FTP_TRP.1.1",name:"مسیر قابل اعتماد - سطح ۱",cat:"مسیر قابل اعتماد"},
  {id:61,code:"FTP_TRP.1.2",name:"مسیر قابل اعتماد - سطح ۲",cat:"مسیر قابل اعتماد"},
  {id:62,code:"FTP_TRP.1.3",name:"مسیر قابل اعتماد - سطح ۳",cat:"مسیر قابل اعتماد"},
];

const CATS=[...new Set(REQUIREMENTS.map(r=>r.cat))];
const SCFG={
  pass:   {label:"قبول",           color:"#22c55e",bg:"#052e16",icon:"✓"},
  fail:   {label:"عدم انطباق",     color:"#ef4444",bg:"#450a0a",icon:"✕"},
  na:     {label:"مصداق ندارد",    color:"#8b5cf6",bg:"#1e0a3a",icon:"◌"},
  pending:{label:"نیاز به بررسی",  color:"#f59e0b",bg:"#431407",icon:"⚠"},
};
const ITEM_STATUS={
  pass:   {label:"قبول",        color:"#22c55e",bg:"#052e16",   icon:"✓"},
  fail:   {label:"عدم انطباق", color:"#ef4444",bg:"#450a0a",   icon:"✕"},
  na:     {label:"مصداق ندارد",color:"#8b5cf6",bg:"#1e0a3a",   icon:"◌"},
  pending:{label:"---",         color:"#475569",bg:"transparent",icon:"○"},
};

// ═══════════════════════════════════════════════════════════════════
//  متغیرهای وضعیت
// ═══════════════════════════════════════════════════════════════════
let selectedId=null, assessments={}, filterCat="همه", filterStatus="همه";
let projectInfo={projectName:"",companyName:"",evaluatorName:""};
let ollamaCfg={url:"http://localhost:11434",model:"llama3"};
let aiLoading=false;

// ═══════════════════════════════════════════════════════════════════
//  localStorage — ذخیره و بازیابی خودکار
// ═══════════════════════════════════════════════════════════════════
const LS_KEY = 'trp_tool_data';

function saveToStorage() {
  try {
    const data = {
      projectInfo,
      ollamaCfg,
      assessments,
      savedAt: new Date().toISOString()
    };
    localStorage.setItem(LS_KEY, JSON.stringify(data));
  } catch(e) {
    console.warn('localStorage save failed:', e);
  }
}

function loadFromStorage() {
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (!raw) return false;
    const data = JSON.parse(raw);
    if (data.projectInfo)  projectInfo  = data.projectInfo;
    if (data.ollamaCfg)    ollamaCfg    = data.ollamaCfg;
    if (data.assessments)  assessments  = data.assessments;
    return true;
  } catch(e) {
    console.warn('localStorage load failed:', e);
    return false;
  }
}

function clearStorage() {
  if (!confirm('آیا مطمئنید؟ تمام داده‌های ارزیابی پاک خواهند شد.')) return;
  localStorage.removeItem(LS_KEY);
  assessments = {};
  projectInfo = {projectName:"",companyName:"",evaluatorName:""};
  selectedId = null;
  renderAll();
  renderMain();
  showToast('داده‌ها پاک شدند ✓');
}

// ذخیره خودکار پس از هر تغییر (debounced)
let _saveTimer;
function autoSave() {
  clearTimeout(_saveTimer);
  _saveTimer = setTimeout(saveToStorage, 600);
}

// ═══════════════════════════════════════════════════════════════════
//  import JSON — بارگذاری از فایل
// ═══════════════════════════════════════════════════════════════════
function importJSON() {
  const inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = '.json';
  inp.onchange = e => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = ev => {
      try {
        const data = JSON.parse(ev.target.result);
        // فرمت export_addition.js
        if (data.requirements) {
          if (data.projectName !== undefined) projectInfo.projectName = data.projectName;
          if (data.companyName !== undefined) projectInfo.companyName = data.companyName;
          if (data.evaluatorName !== undefined) projectInfo.evaluatorName = data.evaluatorName;
          // تبدیل از فرمت JSON به فرمت داخلی
          assessments = {};
          REQUIREMENTS.forEach(req => {
            const rd = data.requirements[req.code];
            if (!rd) return;
            assessments[req.id] = {
              status: rd.status || 'pending',
              description: rd.description || '',
              aiText: rd.aiText || '',
              evidences: rd.evidences || [],
              items: {}
            };
            if (rd.items) {
              Object.keys(rd.items).forEach(idx => {
                assessments[req.id].items[idx] = rd.items[idx];
              });
            }
          });
        }
        // فرمت backup داخلی
        else if (data.assessments) {
          if (data.projectInfo) projectInfo = data.projectInfo;
          if (data.ollamaCfg) ollamaCfg = data.ollamaCfg;
          assessments = data.assessments;
        }
        saveToStorage();
        renderAll();
        renderMain();
        showToast('فایل JSON بارگذاری شد ✓');
      } catch(err) {
        showToast('خطا در خواندن فایل JSON ✕');
      }
    };
    reader.readAsText(file, 'utf-8');
  };
  inp.click();
}

// ═══════════════════════════════════════════════════════════════════
//  export JSON برای Word (fill_trp_template.py)
// ═══════════════════════════════════════════════════════════════════
function exportToJSON() {
  const data = {
    projectName:   projectInfo.projectName   || "",
    companyName:   projectInfo.companyName   || "",
    evaluatorName: projectInfo.evaluatorName || "",
    date:          new Date().toLocaleDateString("fa-IR"),
    requirements:  {}
  };

  REQUIREMENTS.forEach(req => {
    const a     = assessments[req.id] || {};
    const bands = getReqItems(req);

    const itemsData = {};
    bands.forEach((name, i) => {
      const d = getItemData(req.id, i);
      itemsData[String(i)] = {
        name,
        status:      d.status      || "pending",
        description: d.description || "",
        evidences:   (d.evidences  || []).map(ev => ({ name: ev.name, data: ev.data }))
      };
    });

    data.requirements[req.code] = {
      status:      a.status      || "pending",
      description: a.description || "",
      aiText:      a.aiText      || "",
      evidences:   (a.evidences  || []).map(ev => ({ name: ev.name, data: ev.data })),
      items:       itemsData
    };
  });

  const blob = new Blob([JSON.stringify(data, null, 2)],
                        { type: "application/json;charset=utf-8" });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement("a");
  a.href     = url;
  a.download = `TRP_${new Date().toISOString().split("T")[0]}.json`;
  a.click();
  URL.revokeObjectURL(url);
  showToast("فایل JSON دانلود شد ✓ — حالا اجرا کنید: python fill_trp_template.py <file>.json output.docx");
}

// ═══════════════════════════════════════════════════════════════════
//  توابع اصلی
// ═══════════════════════════════════════════════════════════════════
function getReqItems(req){ return REQ_ITEMS[req.code]||[]; }
function getReqHint(code, idx){ const h=(REQ_HINTS[code]||[])[idx]; return (h&&h.length>2)?h:null; }

function getItemData(reqId, itemIdx){
  return (assessments[reqId]?.items||{})[itemIdx]||{status:"pending",description:"",evidences:[]};
}

function setItemData(reqId, itemIdx, patch){
  if(!assessments[reqId]) assessments[reqId]={};
  if(!assessments[reqId].items) assessments[reqId].items={};
  assessments[reqId].items[itemIdx]={...getItemData(reqId,itemIdx),...patch};
  autoCalcStatus(reqId);
  autoSave();
}

function autoCalcStatus(reqId){
  const req=REQUIREMENTS.find(r=>r.id===reqId);
  const items=getReqItems(req);
  if(!items.length) return;
  const statuses=items.map((_,i)=>getItemData(reqId,i).status||"pending");
  if(statuses.every(s=>s==="pending")) assessments[reqId].status="pending";
  else if(statuses.every(s=>s==="pass")) assessments[reqId].status="pass";
  else if(statuses.every(s=>s==="na")) assessments[reqId].status="na";
  else if(statuses.some(s=>s==="fail")) assessments[reqId].status="fail";
  else assessments[reqId].status="pending";
}

// ─── sidebar / header ──────────────────────────────────────────
function init(){
  // بارگذاری از localStorage
  const hadData = loadFromStorage();

  document.getElementById("cat-filters").innerHTML=["همه",...CATS].map(c=>`<button class="filter-btn ${c==="همه"?"active":""}" onclick="setCat('${c}')">${c}</button>`).join("");
  document.getElementById("status-filters").innerHTML=[["همه","همه"],["pass","قبول"],["fail","عدم انطباق"],["na","مصداق ندارد"],["pending","نیاز به بررسی"]].map(([v,l])=>`<button class="filter-btn ${v==="همه"?"active":""}" data-val="${v}" onclick="setSt('${v}')">${l}</button>`).join("");
  renderAll();

  // اگر داده‌ای نبود، مودال پروژه نشان بده
  if(!hadData || !projectInfo.projectName) {
    openProjectModal();
  }
}

function setCat(c){filterCat=c;document.querySelectorAll("#cat-filters .filter-btn").forEach(b=>b.classList.toggle("active",b.textContent===c));renderAll()}
function setSt(s){filterStatus=s;document.querySelectorAll("#status-filters .filter-btn").forEach(b=>b.classList.toggle("active",b.dataset.val===s));renderAll()}
function applyFilters(){renderAll()}
function getFiltered(){
  const q=document.getElementById("search-input").value.toLowerCase();
  return REQUIREMENTS.filter(r=>{
    const mq=!q||r.code.toLowerCase().includes(q)||r.name.includes(q);
    const mc=filterCat==="همه"||r.cat===filterCat;
    const st=(assessments[r.id]||{}).status||"pending";
    const ms=filterStatus==="همه"||st===filterStatus;
    return mq&&mc&&ms;
  });
}
function renderAll(){renderSidebar();updateHeader()}

function getItemProgress(id){
  const req=REQUIREMENTS.find(r=>r.id===id);
  const items=getReqItems(req);
  if(!items.length) return null;
  const done=items.filter((_,i)=>getItemData(id,i).status!=="pending").length;
  return {done,total:items.length};
}

function renderSidebar(){
  const f=getFiltered();
  const grouped={};
  CATS.forEach(c=>{const it=f.filter(r=>r.cat===c);if(it.length)grouped[c]=it});
  let html="";
  for(const[cat,reqs]of Object.entries(grouped)){
    html+=`<div class="cat-label">${cat}</div>`;
    reqs.forEach(r=>{
      const st=(assessments[r.id]||{}).status||"pending";
      const cfg=SCFG[st];
      const prog=getItemProgress(r.id);
      const progHtml=prog?`<div class="item-prog" style="color:${prog.done===prog.total&&prog.done>0?"var(--pass)":"var(--text2)"}">${prog.done}/${prog.total}</div>`:"";
      html+=`<div class="req-item${selectedId===r.id?" active":""}" onclick="selectReq(${r.id})">
        <div class="dot" style="background:${cfg.color}"></div>
        <div style="flex:1;min-width:0"><div class="req-code">${r.code}</div><div class="req-name">${r.name}</div></div>
        ${progHtml}
      </div>`;
    });
  }
  document.getElementById("req-list").innerHTML=html||`<div style="padding:1rem;font-size:.75rem;color:var(--text2);text-align:center">موردی یافت نشد</div>`;
}

function updateHeader(){
  const stats={pass:0,fail:0,na:0,pending:0};
  REQUIREMENTS.forEach(r=>{const s=(assessments[r.id]||{}).status||"pending";stats[s]=(stats[s]||0)+1});
  const done=stats.pass+stats.fail+stats.na;
  const pct=Math.round(done/REQUIREMENTS.length*100);
  document.getElementById("hdr-sub").textContent=`${projectInfo.projectName||"پروژه جدید"} · ${pct}٪ تکمیل`;
  document.getElementById("progress-fill").style.width=pct+"%";
  document.getElementById("hdr-stats").innerHTML=Object.entries(SCFG).map(([k,c])=>`<div class="stat-chip" style="color:${c.color};border-color:${c.color}40;background:${c.bg}">${c.icon} ${stats[k]||0}</div>`).join("");
}

function selectReq(id){selectedId=id;clearHintPanel();renderSidebar();renderMain()}

// ─── main card ──────────────────────────────────────────────────
function renderMain(){
  const req=REQUIREMENTS.find(r=>r.id===selectedId);
  if(!req){
    document.getElementById("main-area").innerHTML=`<div class="empty-state"><div class="empty-icon">🔍</div><div class="empty-title">یک الزام انتخاب کنید</div><div class="empty-desc">از لیست سمت راست، الزامی را برای ارزیابی انتخاب کنید</div></div>`;
    return;
  }
  const a=assessments[selectedId]||{};
  const f=getFiltered(); const idx=f.findIndex(r=>r.id===selectedId);
  const pd=idx<=0?"disabled":"", nd=idx>=f.length-1?"disabled":"";
  const items=getReqItems(req);
  const hasItems=items.length>0;

  const curSt=a.status||"pending";
  const stCfg=SCFG[curSt];

  let progressHtml="";
  if(hasItems){
    const done=items.filter((_,i)=>getItemData(selectedId,i).status!=="pending").length;
    const pct=Math.round(done/items.length*100);
    progressHtml=`<div class="req-progress-wrap">
      <div class="req-progress-bar"><div class="req-progress-fill" style="width:${pct}%"></div></div>
      <span class="req-progress-label">${done} از ${items.length} بند ارزیابی شده</span>
    </div>`;
  }

  let overallStatusHtml="";
  if(!hasItems){
    const stBtns=["pass","fail","na"].map(k=>{
      const c=SCFG[k], active=a.status===k;
      return `<button class="status-btn" style="border-color:${active?c.color:"var(--border2)"};background:${active?c.bg:"transparent"};color:${active?c.color:"var(--text2)"}" onclick="setStatus('${k}')">${c.icon} ${c.label}</button>`;
    }).join("");
    overallStatusHtml=`<div><div class="field-label">وضعیت ارزیابی</div><div class="status-btns">${stBtns}</div></div>`;
  }

  let itemsHtml="";
  if(hasItems){
    itemsHtml=items.map((itemName,i)=>{
      const idata=getItemData(selectedId,i);
      const ist=idata.status||"pending";
      const hint=getReqHint(req.code, i);
      const hasHint=!!hint;
      const evidHtml=(idata.evidences||[]).map((ev,ei)=>`
        <div class="evidence-item">
          <img src="${ev.data}" alt="${ev.name}"/>
          <button class="del-btn" onclick="removeItemEvidence(${i},${ei})">×</button>
        </div>`).join("");
      const stBtns=["pass","fail","na"].map(k=>{
        const c=ITEM_STATUS[k], active=ist===k;
        return `<button class="item-status-btn ${active?"active-"+k:""}" 
          style="border-color:${active?c.color:"var(--border2)"};background:${active?c.bg:"transparent"};color:${active?c.color:"var(--text2)"}"
          onclick="setItemStatus(${i},'${k}')">${c.icon} ${c.label}</button>`;
      }).join("");
      return `
        <div class="band-card${hasHint?" has-hint":""}" id="band-${i}" onclick="showHint(${i},'${itemName.replace(/'/g,"\\'")}')">
          <div class="band-header">
            <div class="band-num">${i+1}</div>
            <div class="band-title">${itemName}</div>
            <div style="display:flex;align-items:center;gap:6px;flex-shrink:0">
              ${hasHint?`<span class="hint-dot" title="راهنما دارد">💡</span>`:""}
              <div class="band-status-wrap">${stBtns}</div>
            </div>
          </div>
          <div class="band-body">
            <textarea class="band-textarea" rows="2" placeholder="توضیحات این بند..." 
              oninput="saveItemDesc(${i},this.value)" onclick="event.stopPropagation()">${idata.description||""}</textarea>
            <div class="band-evidence-row">
              ${evidHtml}
              <div class="band-upload" onclick="event.stopPropagation();triggerItemUpload(${i})">
                <span style="font-size:1.1rem">+</span><span>تصویر</span>
              </div>
            </div>
            <input id="file-inp-${i}" type="file" accept="image/*" multiple style="display:none" 
              onchange="addItemEvidence(${i},event)"/>
          </div>
        </div>`;
    }).join("");
  }

  let globalFieldsHtml="";
  if(!hasItems){
    const evItems=(a.evidences||[]).map((ev,i)=>`<div class="evidence-item"><img src="${ev.data}" alt="${ev.name}"/><button class="del-btn" onclick="removeEvidence(${i})">×</button></div>`).join("");
    globalFieldsHtml=`
      <div>
        <div class="field-label">توضیحات ارزیاب</div>
        <textarea class="field-textarea" id="desc-area" rows="4" placeholder="نتایج بررسی، یافته‌ها..." oninput="saveDesc()">${a.description||""}</textarea>
      </div>
      <div>
        <div class="field-label">شواهد و مستندات (PoC)</div>
        <div class="evidence-grid">
          ${evItems}
          <div class="upload-btn" onclick="document.getElementById('file-inp-global').click()"><span style="font-size:1.3rem">+</span><span>افزودن شاهد</span></div>
        </div>
        <input id="file-inp-global" type="file" accept="image/*" multiple style="display:none" onchange="addEvidence(event)"/>
      </div>`;
  }

  const statusBadge=hasItems
    ?`<div class="auto-status-badge" style="color:${stCfg.color};border-color:${stCfg.color}40;background:${stCfg.bg}">${stCfg.icon} ${stCfg.label} <span style="opacity:.6;font-size:.6rem">(خودکار)</span></div>`
    :"";

  document.getElementById("main-area").innerHTML=`
    <div class="card">
      <div class="card-header">
        <div style="flex:1;min-width:0">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:5px">
            <div class="card-code">${req.code}</div>
            ${statusBadge}
          </div>
          <div class="card-name">${req.name}</div>
          <div class="card-cat">${req.cat}</div>
          ${progressHtml}
        </div>
        <div class="nav-btns">
          <button class="btn btn-ghost btn-sm" onclick="navPrev()" ${pd}>‹ قبلی</button>
          <button class="btn btn-ghost btn-sm" onclick="navNext()" ${nd}>بعدی ›</button>
        </div>
      </div>
      <div class="card-body">
        ${overallStatusHtml}
        ${hasItems?`<div class="bands-list">${itemsHtml}</div>`:""}
        ${globalFieldsHtml}
        <div class="ai-section">
          <div class="ai-header">
            <div class="ai-badge">✦ متن ارزیابی Ollama AI</div>
            <button class="btn btn-primary btn-sm" id="ai-btn" onclick="generateAI()">⟳ تولید متن</button>
          </div>
          <div id="ai-output">${a.aiText?`<div class="ai-text">${a.aiText}</div>`:`<div class="ai-placeholder">وضعیت را تنظیم کنید سپس «تولید متن» را بزنید</div>`}</div>
        </div>
        <div class="actions-row">
          <div style="font-size:.7rem;color:var(--text2)">الزام ${idx+1} از ${f.length}</div>
          <div style="display:flex;gap:7px">
            <button class="btn btn-ghost btn-sm" onclick="clearAssessment()">پاک کردن</button>
            <button class="btn btn-primary btn-sm" onclick="navNext()" ${nd}>الزام بعدی ›</button>
          </div>
        </div>
      </div>
    </div>`;
}

// ─── hint card ──────────────────────────────────────────────────
let activeHintIdx=null;
function showHint(itemIdx, itemName){
  const req=REQUIREMENTS.find(r=>r.id===selectedId);
  if(!req) return;
  const hint=getReqHint(req.code, itemIdx);
  document.querySelectorAll('.band-card').forEach((el,i)=>el.classList.toggle('band-active', i===itemIdx));
  activeHintIdx=itemIdx;
  const cardEmpty=document.getElementById('hint-card-empty');
  const cardBody=document.getElementById('hint-card-body');
  const bandEl=document.getElementById('hint-card-band');
  const textEl=document.getElementById('hint-card-text');
  if(hint){
    cardEmpty.style.display='none';
    cardBody.style.display='flex';
    bandEl.textContent=itemName;
    textEl.textContent=hint;
  } else {
    cardBody.style.display='none';
    cardEmpty.style.display='flex';
    cardEmpty.innerHTML=`
      <span class="hint-card-empty-icon">📋</span>
      <span class="hint-card-empty-title">${itemName}</span>
      <span class="hint-card-empty-sub">راهنمای خاصی برای این بند در سند تعریف نشده است</span>`;
  }
}

function clearHintPanel(){
  activeHintIdx=null;
  document.querySelectorAll('.band-card').forEach(el=>el.classList.remove('band-active'));
  const cardEmpty=document.getElementById('hint-card-empty');
  const cardBody=document.getElementById('hint-card-body');
  if(cardEmpty){
    cardEmpty.style.display='flex';
    cardEmpty.innerHTML=`
      <span class="hint-card-empty-icon">💡</span>
      <span class="hint-card-empty-title">راهنمای بند</span>
      <span class="hint-card-empty-sub">روی هر بند کلیک کنید تا راهنمای ارزیابی آن اینجا نمایش داده شود</span>`;
  }
  if(cardBody) cardBody.style.display='none';
}

// ─── item actions ────────────────────────────────────────────────
function setItemStatus(itemIdx, st){
  setItemData(selectedId, itemIdx, {status:st});
  renderAll();
  renderMain();
}
function saveItemDesc(itemIdx, val){
  setItemData(selectedId, itemIdx, {description:val});
}
function triggerItemUpload(itemIdx){
  document.getElementById(`file-inp-${itemIdx}`).click();
}
function addItemEvidence(itemIdx, e){
  Array.from(e.target.files).forEach(file=>{
    const reader=new FileReader();
    reader.onload=ev=>{
      const idata=getItemData(selectedId,itemIdx);
      setItemData(selectedId,itemIdx,{evidences:[...(idata.evidences||[]),{name:file.name,data:ev.target.result}]});
      renderMain();
    };
    reader.readAsDataURL(file);
  });
  e.target.value="";
}
function removeItemEvidence(itemIdx, evIdx){
  const idata=getItemData(selectedId,itemIdx);
  const evs=[...(idata.evidences||[])];
  evs.splice(evIdx,1);
  setItemData(selectedId,itemIdx,{evidences:evs});
  renderMain();
}

// ─── global actions ───────────────────────────────────────────────
function setStatus(s){
  if(!selectedId)return;
  assessments[selectedId]={...assessments[selectedId]||{},status:s};
  autoSave();
  renderAll();renderMain();
}
function saveDesc(){
  if(!selectedId)return;
  assessments[selectedId]={...assessments[selectedId]||{},description:document.getElementById("desc-area").value};
  autoSave();
}
function addEvidence(e){
  Array.from(e.target.files).forEach(file=>{
    const reader=new FileReader();
    reader.onload=ev=>{
      const cur=assessments[selectedId]||{};
      assessments[selectedId]={...cur,evidences:[...(cur.evidences||[]),{name:file.name,data:ev.target.result}]};
      autoSave();
      renderMain();
    };
    reader.readAsDataURL(file);
  });
  e.target.value="";
}
function removeEvidence(idx){
  const cur=assessments[selectedId]||{};
  const evs=[...(cur.evidences||[])];
  evs.splice(idx,1);
  assessments[selectedId]={...cur,evidences:evs};
  autoSave();
  renderMain();
}
function clearAssessment(){
  if(!selectedId)return;
  delete assessments[selectedId];
  autoSave();
  renderAll();renderMain();
}
function navPrev(){const f=getFiltered();const i=f.findIndex(r=>r.id===selectedId);if(i>0)selectReq(f[i-1].id)}
function navNext(){const f=getFiltered();const i=f.findIndex(r=>r.id===selectedId);if(i<f.length-1)selectReq(f[i+1].id)}

// ─── AI ──────────────────────────────────────────────────────────
async function generateAI(){
  if(aiLoading||!selectedId)return;
  const req=REQUIREMENTS.find(r=>r.id===selectedId);
  const a=assessments[selectedId]||{};
  const items=getReqItems(req);
  let itemsSummary="";
  if(items.length){
    itemsSummary="\nوضعیت بندها:\n"+items.map((name,i)=>{
      const idata=getItemData(selectedId,i);
      const st=ITEM_STATUS[idata.status||"pending"].label;
      return `  ${i+1}. ${name} → ${st}${idata.description?" ("+idata.description+")":""}`;
    }).join("\n");
  }
  const prompt=`تو یک ارزیاب امنیتی حرفه‌ای سامانه‌های تحت وب هستی. برای الزام امنیتی زیر یک متن ارزیابی فارسی حرفه‌ای بنویس.\n\nالزام: ${req.code} - ${req.name}\nدسته: ${req.cat}\nوضعیت کلی: ${SCFG[a.status||"pending"].label}${itemsSummary}\n\nدستورالعمل: متن حرفه‌ای و رسمی، نتیجه‌گیری واضح، حداکثر ۳ پاراگراف، فقط متن ارزیابی بدون عنوان.`;
  aiLoading=true;
  const btn=document.getElementById("ai-btn");
  const out=document.getElementById("ai-output");
  if(btn)btn.innerHTML=`<div class="spinner"></div> در حال تولید...`;
  if(out)out.innerHTML=`<div class="ai-placeholder">در حال ارتباط با Ollama...</div>`;
  try{
    const res=await fetch(`${ollamaCfg.url}/api/generate`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({model:ollamaCfg.model,prompt,stream:false})});
    if(!res.ok)throw new Error(`HTTP ${res.status}`);
    const data=await res.json();
    const text=data.response||"پاسخی دریافت نشد";
    assessments[selectedId]={...assessments[selectedId]||{},aiText:text};
    autoSave();
    if(out)out.innerHTML=`<div class="ai-text">${text}</div>`;
    showToast("متن ارزیابی تولید شد ✓");
  }catch(err){
    if(out)out.innerHTML=`<div class="ai-text" style="color:var(--fail)">خطا در اتصال به Ollama: ${err.message}\n\nمطمئن شوید Ollama در حال اجراست و CORS فعال است (OLLAMA_ORIGINS=*)</div>`;
    showToast("خطا در اتصال ✕");
  }
  aiLoading=false;
  if(btn)btn.innerHTML=`⟳ تولید متن`;
}

// ─── Modals ──────────────────────────────────────────────────────
async function testOllama(){
  const url=document.getElementById("ollama-url").value.trim();
  const el=document.getElementById("ollama-test-result");
  el.textContent="در حال بررسی...";el.className="test-status checking";
  try{
    const res=await fetch(`${url}/api/tags`,{signal:AbortSignal.timeout(5000)});
    if(!res.ok)throw new Error(`HTTP ${res.status}`);
    const data=await res.json();
    const models=(data.models||[]).map(m=>m.name).join("، ")||"مدلی یافت نشد";
    el.textContent=`✓ اتصال برقرار! مدل‌ها: ${models}`;el.className="test-status ok";
  }catch(e){el.textContent=`✕ خطا: ${e.message}`;el.className="test-status err"}
}
function openProjectModal(){
  document.getElementById("proj-name").value=projectInfo.projectName;
  document.getElementById("proj-company").value=projectInfo.companyName;
  document.getElementById("proj-evaluator").value=projectInfo.evaluatorName;
  document.getElementById("project-modal").style.display="flex";
}
function closeProjectModal(){document.getElementById("project-modal").style.display="none"}
function saveProject(){
  projectInfo={projectName:document.getElementById("proj-name").value,companyName:document.getElementById("proj-company").value,evaluatorName:document.getElementById("proj-evaluator").value};
  saveToStorage();
  closeProjectModal();updateHeader();
}
function openOllamaModal(){
  document.getElementById("ollama-url").value=ollamaCfg.url;
  document.getElementById("ollama-model").value=ollamaCfg.model;
  document.getElementById("ollama-test-result").textContent="";
  document.getElementById("ollama-modal").style.display="flex";
}
function closeOllamaModal(){document.getElementById("ollama-modal").style.display="none"}
function saveOllama(){
  ollamaCfg.url=document.getElementById("ollama-url").value.trim().replace(/\/$/,"");
  ollamaCfg.model=document.getElementById("ollama-model").value.trim();
  saveToStorage();
  closeOllamaModal();showToast("تنظیمات Ollama ذخیره شد ✓");
}



let toastTimer;
function showToast(msg){
  const el=document.getElementById("toast-el");el.textContent=msg;el.style.display="block";
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.style.display="none",3000);
}

init();
