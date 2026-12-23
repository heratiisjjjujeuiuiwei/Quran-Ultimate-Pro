
import aiohttp

API_BASE = "https://api.mp3quran.net/v4"
TIMEOUT = aiohttp.ClientTimeout(total=25)


async def get_surah_audio_url(surah: int) -> str:

    if not 1 <= surah <= 114:
        raise ValueError("شماره سوره نامعتبر است.")

    async with aiohttp.ClientSession(
        timeout=TIMEOUT
    ) as session:

        # Find Mishary Alafasy
        async with session.get(
            f"{API_BASE}/reciters",
            params={"q": "Mishary Alafasy"}
        ) as response:

            response.raise_for_status()
            data = await response.json()

            reciters = data.get("data", [])

            reciter = next(
                (
                    item for item in reciters
                    if item.get("code") == "mishary-alafasy"
                ),
                None
            )

            if not reciter:
                raise ValueError("قاری مشاری پیدا نشد.")

        # Get his recitations
        async with session.get(
            f"{API_BASE}/recitations",
            params={"reciter": reciter["code"]}
        ) as response:

            response.raise_for_status()
            data = await response.json()

            recitations = data.get("data", [])

            if not recitations:
                raise ValueError("تلاوت قاری موجود نیست.")

            recitation_code = recitations[0]["code"]

        # Get surah audio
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
                raise ValueError("فایل صوتی پیدا نشد.")

            return audio_url
