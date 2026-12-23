from datetime import datetime, timezone

from app.quran import quran


def get_daily_ayah():
    """
    انتخاب یک آیه ثابت برای هر روز.
    """

    all_ayahs = []

    for surah in range(1, 115):
        all_ayahs.extend(quran.get_surah(surah))

    if not all_ayahs:
        raise ValueError("آیات قرآن در دسترس نیستند.")

    today = datetime.now(timezone.utc).date()

    day_number = today.toordinal()

    index = day_number % len(all_ayahs)

    return all_ayahs[index]
