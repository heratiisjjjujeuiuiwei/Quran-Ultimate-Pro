
import aiohttp


API_BASE = "https://quranenc.com/api/v1"

TRANSLATION_KEY = "persian_ih"

TIMEOUT = aiohttp.ClientTimeout(total=20)


async def get_surah_translation(surah: int) -> list[dict]:
    """
    دریافت ترجمه تمام آیات یک سوره.
    """

    if not 1 <= surah <= 114:
        raise ValueError("شماره سوره باید بین ۱ تا ۱۱۴ باشد.")

    url = (
        f"{API_BASE}/translation/sura/"
        f"{TRANSLATION_KEY}/{surah}"
    )

    async with aiohttp.ClientSession(
        timeout=TIMEOUT
    ) as session:

        async with session.get(url) as response:

            if response.status == 404:
                raise ValueError("ترجمه این سوره پیدا نشد.")

            response.raise_for_status()

            data = await response.json()

            return data.get("result", [])


async def get_ayah_translation(
    surah: int,
    ayah: int
) -> dict:
    """
    دریافت ترجمه یک آیه.
    """

    if not 1 <= surah <= 114:
        raise ValueError("شماره سوره نامعتبر است.")

    if ayah < 1:
        raise ValueError("شماره آیه نامعتبر است.")

    url = (
        f"{API_BASE}/translation/aya/"
        f"{TRANSLATION_KEY}/{surah}/{ayah}"
    )

    async with aiohttp.ClientSession(
        timeout=TIMEOUT
    ) as session:

        async with session.get(url) as response:

            if response.status == 404:
                raise ValueError("ترجمه آیه پیدا نشد.")

            response.raise_for_status()

            data = await response.json()

            result = data.get("result")

            if not result:
                raise ValueError("پاسخ ترجمه خالی است.")

            return result
