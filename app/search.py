
import unicodedata

from app.quran import quran


def normalize_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)

    result = []

    for char in text:
        if unicodedata.category(char) == "Mn":
            continue

        if char in "أإآٱ":
            char = "ا"

        elif char == "ى":
            char = "ي"

        result.append(char)

    return "".join(result).strip().lower()


def search_ayahs(query: str, limit: int = 20):
    query = normalize_arabic(query)

    if not query:
        return []

    results = []

    for surah_number, ayahs in quran.ayahs.items():
        for ayah in ayahs:

            normalized_text = normalize_arabic(ayah.text)

            if query in normalized_text:
                results.append(ayah)

                if len(results) >= limit:
                    return results

    return results
