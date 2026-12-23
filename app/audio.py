
import aiohttp

API_BASE = "https://api.mp3quran.net/v4"

RECITER_CODE = "mishary-alafasy"

TIMEOUT = aiohttp.ClientTimeout(total=25)


async def get_surah_audio_url(surah: int) -> str:

    if not 1 <= surah <= 114:
        raise ValueError("شماره سوره نامعتبر است.")

    async with aiohttp.ClientSession(
        timeout=TIMEOUT
    ) as session:

        # Find Mishary Alafasy's recitation
        async with session.get(
            f"{API_BASE}/recitations",
            params={"reciter": RECITER_CODE}
        ) as response:

            response.raise_for_status()
            data = await response.json()

            recitations = data.get("data", [])

            if not recitations:
                raise ValueError("تلاوت قاری پیدا نشد.")

            recitation_code = recitations[0]["code"]

        # Get the surah audio
        url = (
            f"{API_BASE}/recitations/"
            f"{recitation_code}/surahs/{surah}"
        )

        async with session.get(url) as response:

            response.raise_for_status()
            data = await response.json()

            audio_url = (
                data.get("data", {})
                .get("files", {})
                .get("original", {})
                .get("url")
            )

            if not audio_url:
                raise ValueError("لینک صوتی موجود نیست.")

            return audio_url
