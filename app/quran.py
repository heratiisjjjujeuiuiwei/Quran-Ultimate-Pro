
from dataclasses import dataclass
from pathlib import Path


QURAN_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "quran.txt"
)


@dataclass(frozen=True)
class Ayah:
    surah: int
    number: int
    text: str


class QuranEngine:

    def __init__(self):
        self.ayahs: dict[int, list[Ayah]] = {}
        self.load()

    def load(self):

        if not QURAN_FILE.exists():
            raise FileNotFoundError(
                f"Quran file not found: {QURAN_FILE}"
            )

        loaded = {}

        with QURAN_FILE.open(
            "r",
            encoding="utf-8-sig"
        ) as file:

            for line_number, raw_line in enumerate(file, 1):

                line = raw_line.rstrip("\r\n")

                # Ignore empty lines and copyright comments.
                if not line.strip() or line.lstrip().startswith("#"):
                    continue

                parts = line.split("|", 2)

                if len(parts) != 3:
                    raise ValueError(
                        f"Invalid Quran format at line {line_number}"
                    )

                try:
                    surah = int(parts[0].strip())
                    number = int(parts[1].strip())

                except ValueError:
                    raise ValueError(
                        f"Invalid numbers at line {line_number}"
                    )

                text = parts[2].strip()

                if not 1 <= surah <= 114:
                    raise ValueError(
                        f"Invalid surah number at line {line_number}"
                    )

                if number < 1 or not text:
                    raise ValueError(
                        f"Invalid ayah at line {line_number}"
                    )

                loaded.setdefault(surah, [])

                if loaded[surah]:
                    previous = loaded[surah][-1].number

                    if number != previous + 1:
                        raise ValueError(
                            f"Invalid ayah sequence at line {line_number}"
                        )

                loaded[surah].append(
                    Ayah(
                        surah=surah,
                        number=number,
                        text=text
                    )
                )

        if len(loaded) != 114:
            raise ValueError(
                f"Expected 114 surahs, found {len(loaded)}"
            )

        self.ayahs = loaded

    def get_surah(self, surah: int) -> list[Ayah]:

        if surah not in self.ayahs:
            raise ValueError("Surah not found")

        return self.ayahs[surah]

    def get_ayah(self, surah: int, number: int) -> Ayah:

        verses = self.get_surah(surah)

        if number < 1 or number > len(verses):
            raise ValueError("Ayah not found")

        return verses[number - 1]

    def total_ayahs(self, surah: int) -> int:

        return len(self.get_surah(surah))


quran = QuranEngine()
