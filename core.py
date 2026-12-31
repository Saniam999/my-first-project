import re
from datetime import datetime, timedelta, timezone

VALID_RECURRENCES = {
    "none", "daily", "weekly", "monthly", "custom"
}

def clean_title(title):
    if not isinstance(title, str):
        raise ValueError("عنوان باید متن باشد")
    value = " ".join(title.split())
    if not value:
        raise ValueError("عنوان خالی است")
    if len(value) > 200:
        raise ValueError("عنوان بیش از حد طولانی است")
    return value

def validate_recurrence(kind, interval=1):
    if kind not in VALID_RECURRENCES:
        raise ValueError("نوع تکرار نامعتبر است")
    if not isinstance(interval, int) or isinstance(interval, bool) or interval < 1:
        raise ValueError("فاصله نامعتبر است")
    if kind != "custom":
        interval = 1
    return kind, interval

def reminder_schedule(first_at, interval_minutes, total_count):
    if first_at.tzinfo is None or first_at.utcoffset() is None:
        raise ValueError("منطقه زمانی مشخص نیست")
    if not isinstance(interval_minutes, int) or isinstance(interval_minutes, bool) or interval_minutes < 0:
        raise ValueError("فاصله نامعتبر است")
    if not isinstance(total_count, int) or isinstance(total_count, bool) or not 1 <= total_count <= 20:
        raise ValueError("تعداد باید بین ۱ تا ۲۰ باشد")
    return [
        first_at + timedelta(minutes=interval_minutes * i)
        for i in range(total_count)
    ]

def next_reminder(first_at, interval_minutes, total_count, sent_count):
    schedule = reminder_schedule(first_at, interval_minutes, total_count)
    if not isinstance(sent_count, int) or isinstance(sent_count, bool) or not 0 <= sent_count <= total_count:
        raise ValueError("تعداد ارسال نامعتبر است")
    return schedule[sent_count] if sent_count < total_count else None

def parse_iso_datetime(value):
    try:
        result = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("تاریخ نامعتبر است") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("منطقه زمانی مشخص نیست")
    return result.astimezone(timezone.utc)

def normalize_clock(value):
    if not isinstance(value, str):
        raise ValueError("زمان باید متن باشد")

    digits = "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩"
    value = value.translate(
        str.maketrans(digits, "01234567890123456789")
    )

    s = re.sub(r"^ساعت\s*", "", value.strip().lower())
    s = re.sub(r"\s+", " ", s)

    period = None
    patterns = [
        (r"قبل از ظهر|صبح", "am"),
        (r"بعد از ظهر|بعدازظهر|عصر", "pm"),
        (r"ظهر", "noon"),
        (r"شب", "night"),
    ]

    for pattern, name in patterns:
        if re.search(pattern, s):
            period = name
            s = re.sub(pattern, "", s).strip()
            break

    s = s.replace("：", ":")
    explicit_24h = False

    if ":" in s:
        if not re.fullmatch(r"\d{1,2}:\d{2}", s):
            raise ValueError("قالب ساعت نامعتبر است")
        h, m = map(int, s.split(":"))
        explicit_24h = period is None

    elif re.fullmatch(r"\d{3,4}", s):
        raw = s.zfill(4)
        h, m = int(raw[:2]), int(raw[2:])
        explicit_24h = period is None

    elif re.fullmatch(r"\d{1,2}", s):
        h, m = int(s), 0

    else:
        raise ValueError("ساعت قابل تشخیص نیست")

    if not 0 <= m <= 59:
        raise ValueError("دقیقه نامعتبر است")

    if period:
        if not 1 <= h <= 12:
            raise ValueError("ساعت صبح یا شب باید بین ۱ تا ۱۲ باشد")
        if period == "am":
            h = 0 if h == 12 else h
        elif period == "pm":
            h = 12 if h == 12 else h + 12
        elif period == "noon":
            h = 12
        elif period == "night":
            h = 0 if h == 12 else h + 12

    elif not explicit_24h and 1 <= h <= 12:
        raise ValueError("لطفاً صبح، ظهر یا شب را مشخص کن")

    if not 0 <= h <= 23:
        raise ValueError("ساعت نامعتبر است")

    return f"{h:02d}{m:02d}"
