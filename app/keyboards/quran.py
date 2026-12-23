
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


SURAH_NAMES = [
    "الفاتحة", "البقرة", "آل عمران", "النساء",
    "المائدة", "الأنعام", "الأعراف", "الأنفال",
    "التوبة", "يونس", "هود", "يوسف",
    "الرعد", "إبراهيم", "الحجر", "النحل",
    "الإسراء", "الكهف", "مريم", "طه",
    "الأنبياء", "الحج", "المؤمنون", "النور",
    "الفرقان", "الشعراء", "النمل", "القصص",
    "العنكبوت", "الروم", "لقمان", "السجدة",
    "الأحزاب", "سبأ", "فاطر", "يس",
    "الصافات", "ص", "الزمر", "غافر",
    "فصلت", "الشورى", "الزخرف", "الدخان",
    "الجاثية", "الأحقاف", "محمد", "الفتح",
    "الحجرات", "ق", "الذاريات", "الطور",
    "النجم", "القمر", "الرحمن", "الواقعة",
    "الحديد", "المجادلة", "الحشر", "الممتحنة",
    "الصف", "الجمعة", "المنافقون", "التغابن",
    "الطلاق", "التحريم", "الملك", "القلم",
    "الحاقة", "المعارج", "نوح", "الجن",
    "المزمل", "المدثر", "القيامة", "الإنسان",
    "المرسلات", "النبأ", "النازعات", "عبس",
    "التكوير", "الانفطار", "المطففين", "الانشقاق",
    "البروج", "الطارق", "الأعلى", "الغاشية",
    "الفجر", "البلد", "الشمس", "الليل",
    "الضحى", "الشرح", "التين", "العلق",
    "القدر", "البينة", "الزلزلة", "العاديات",
    "القارعة", "التكاثر", "العصر", "الهمزة",
    "الفيل", "قريش", "الماعون", "الكوثر",
    "الكافرون", "النصر", "المسد", "الإخلاص",
    "الفلق", "الناس"
]


SURAHS_PER_PAGE = 20
TOTAL_SURAHS = 114
TOTAL_PAGES = 6


def surah_keyboard(page: int = 0):

    if not isinstance(page, int) or not 0 <= page < TOTAL_PAGES:
        page = 0

    if len(SURAH_NAMES) != TOTAL_SURAHS:
        raise ValueError("تعداد نام سوره‌ها باید ۱۱۴ باشد.")

    start = page * SURAHS_PER_PAGE
    end = min(start + SURAHS_PER_PAGE, TOTAL_SURAHS)

    rows = []

    for index in range(start, end, 2):

        row = []

        for number in range(index, min(index + 2, end)):

            row.append(
                InlineKeyboardButton(
                    text=f"{number + 1}. {SURAH_NAMES[number]}",
                    callback_data=f"surah:{number + 1}"
                )
            )

        rows.append(row)

    navigation = []

    if page > 0:
        navigation.append(
            InlineKeyboardButton(
                text="⬅️ قبلی",
                callback_data=f"surah_page:{page - 1}"
            )
        )

    if page < TOTAL_PAGES - 1:
        navigation.append(
            InlineKeyboardButton(
                text="بعدی ➡️",
                callback_data=f"surah_page:{page + 1}"
            )
        )

    if navigation:
        rows.append(navigation)

    return InlineKeyboardMarkup(inline_keyboard=rows)
