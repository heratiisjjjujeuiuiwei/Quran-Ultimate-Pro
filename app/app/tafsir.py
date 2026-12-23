import aiohttp


API_BASE = "https://quranenc.com/api/v1"
TAFSIR_KEY = "arabic_moyassar"

TIMEOUT = aiohttp.ClientTimeout(total=20)


async def get_ayah_tafsir(
    surah: int,
    ayah: int
) -> dict:

    if not 1 <= surah <= 114:
        raise ValueError("شماره سوره نامعتبر است.")

    if ayah < 1:
        raise ValueError("شماره آیه نامعتبر است.")

    url = (
        f"{API_BASE}/translation/aya/"
        f"{TAFSIR_KEY}/{surah}/{ayah}"
    )

    async with aiohttp.ClientSession(
        timeout=TIMEOUT
    ) as session:

        async with session.get(url) as response:

            response.raise_for_status()

            data = await response.json()

            result = data.get("result")

            if not result:
                raise ValueError("تفسیر آیه پیدا نشد.")

            return result
