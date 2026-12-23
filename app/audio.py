
def get_surah_audio_url(surah: int) -> str:
    if not 1 <= surah <= 114:
        raise ValueError("شماره سوره نامعتبر است.")

    return (
        f"https://server8.mp3quran.net/afs/"
        f"{surah:03d}.mp3"
    )
