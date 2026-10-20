#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["edge-tts==7.3.1", "num2words==0.5.14", "mutagen==1.47.0"]
# ///
"""uv run scripts/generate_article_audio.py austria-university-budget --langs ru uk

Use --check for the offline extraction/normalization check, or --text-only to
review narration in a temporary folder before making MP3s. The website needs
none of these Python dependencies. Edge TTS 7.3.1 fixes the October 2026 API move.
"""
import argparse
import asyncio
import hashlib
import html
import json
import re
import tempfile
from pathlib import Path

import edge_tts
from mutagen.id3 import TIT2, TLAN, TPE1, TXXX
from mutagen.mp3 import MP3
from num2words import num2words

ROOT = Path(__file__).resolve().parents[1]
VOICES = {"ru": "ru-RU-DmitryNeural", "uk": "uk-UA-OstapNeural", "en": "en-US-GuyNeural", "de": "de-DE-ConradNeural"}
LANGUAGES = {"ru": "rus", "uk": "ukr", "en": "eng", "de": "deu"}
ABBREVIATIONS = {
    "ru": {"ВВП": "вэ вэ пэ", "OECD": "ОЭСР", "FTE": "эф ти и", "ESSOSS": "эссосс", "IT:U": "ай ти ю", "Wissensbilanz": "Виссенсбиланц", "Umlageverfahren": "умлагеферфарен"},
    "uk": {"ВВП": "ве ве пе", "OECD": "ОЕСР", "FTE": "еф ті і", "ESSOSS": "ессосс", "IT:U": "ай ті ю", "Wissensbilanz": "Віссенсбіланц", "Umlageverfahren": "умлагеферфарен"},
    "en": {"FTE": "F T E", "OECD": "O E C D", "IT:U": "I T U"},
    "de": {"FTE": "Vollzeitäquivalente", "OECD": "O E C D", "IT:U": "I T U"},
}


def number_words(value, lang, **kwargs):
    value = value.replace(",", ".")
    if lang == "uk" and "." in value:
        whole, fraction = value.split(".")
        if 1 <= len(fraction) <= 3:
            singular = lambda n: int(n) % 10 == 1 and int(n) % 100 != 11
            whole_unit = "ціла" if singular(whole) else "цілих"
            units = [("десята", "десятих"), ("сота", "сотих"), ("тисячна", "тисячних")]
            unit = units[len(fraction) - 1][0 if singular(fraction) else 1]
            return f"{num2words(int(whole), lang=lang, gender='feminine')} {whole_unit} {num2words(int(fraction), lang=lang, gender='feminine')} {unit}"
    return num2words(value, lang=lang, **kwargs)


def percent_unit(value, lang):
    if lang in ("en", "de"):
        return {"en": "percent", "de": "Prozent"}[lang]
    if re.search(r"[.,]", value):
        return {"ru": "процента", "uk": "відсотка"}[lang]
    n = int(value)
    index = 0 if n % 10 == 1 and n % 100 != 11 else 1 if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 2
    return {"ru": ("процент", "процента", "процентов"), "uk": ("відсоток", "відсотки", "відсотків")}[lang][index]


def normalize_speech(text, lang):
    # Remove grouping before treating commas/dots as decimal separators.
    if lang == "en":
        text = re.sub(r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b", lambda m: m[0].replace(",", ""), text)
    elif lang == "de":
        text = re.sub(r"\b\d{1,3}(?:\.\d{3})+(?:,\d+)?\b", lambda m: m[0].replace(".", ""), text)
    text = re.sub(r"(?<=\d)[\u00a0\u202f](?=\d{3}\b)", "", text)
    text = re.sub(r"\b(\d{4})/(\d{2})\b", lambda m: f"{m[1]}-{m[1][:2]}{m[2]}", text)

    def percentage_range(match):
        low, high = match[1], match[2]
        if lang in ("ru", "uk"):
            start = {"ru": "от", "uk": "від"}[lang]
            unit = {"ru": "процентов", "uk": "відсотків"}[lang]
            return f"{start} {number_words(low, lang, case='genitive')} до {number_words(high, lang, case='genitive')} {unit}"
        return f"{number_words(low, lang)} {'to' if lang == 'en' else 'bis'} {number_words(high, lang)} {percent_unit(high, lang)}"

    text = re.sub(r"\b(\d+(?:[.,]\d+)?)\s*[-–]\s*(\d+(?:[.,]\d+)?)\s*%", percentage_range, text)
    text = re.sub(r"\b(\d+(?:[.,]\d+)?)\s*%", lambda m: f"{number_words(m[1], lang)} {percent_unit(m[1], lang)}", text)
    text = re.sub(r"\b\d+[.,]\d+\b", lambda m: number_words(m[0], lang), text)
    for abbreviation, spoken in ABBREVIATIONS[lang].items():
        text = re.sub(rf"(?<!\w){re.escape(abbreviation)}(?!\w)", spoken, text)
    return re.sub(r"[ \t]+", " ", text).strip()


def narration(markdown, lang):
    _, frontmatter, body = markdown.split("---", 2)
    raw_title = re.search(r"^title:\s*(.+)$", frontmatter, re.M)[1].strip()
    title = json.loads(raw_title) if raw_title.startswith('"') else raw_title.strip("'").replace("''", "'")
    body = re.sub(r"<figure\b.*?</figure>", "", body, flags=re.S | re.I)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"!\[[^\]]*\]\([^\n]*?\)", "", body)
    body = re.sub(r"\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", body)
    body = re.sub(r"https?://\S+", "", body)
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"(?m)^\s*#{1,6}\s+", "", body)
    body = re.sub(r"(?m)^\|.*$", "", body)
    body = re.sub(r"[*_`]", "", body)
    text = normalize_speech(html.unescape(f"{title}.\n\n{body}"), lang)
    return title, re.sub(r"\n{3,}", "\n\n", text)


def check():
    sample = '---\ntitle: "Example"\n---\n# Heading\n[Prose](https://example.org). 81,3 миллиона, 10-15%.\n<figure><svg>SECRET CHART DATA</svg></figure>\n<!-- chart:pension -->'
    _, spoken = narration(sample, "ru")
    assert all(forbidden not in spoken for forbidden in ("https", "SECRET", "figure", "chart:", "#", "%", "81,3"))
    assert "восемьдесят одна целая три десятых" in spoken and "от десяти до пятнадцати процентов" in spoken
    assert "одна ціла три десятих" in normalize_speech("1,3", "uk")
    assert "one thousand" not in normalize_speech("1,000 euros", "en")  # integers stay with the native voice
    assert "1000 euros" == normalize_speech("1,000 euros", "en")
    assert "siebenundvierzig Komma eins Prozent" == normalize_speech("47,1%", "de")
    print("Narration extraction and multilingual numeric normalization passed.")


async def generate(slug, lang, text_only):
    source = ROOT / "src/content/blog" / lang / f"{slug}.md"
    title, text = narration(source.read_text(), lang)
    if not text or len(text.split()) < 100:
        raise ValueError(f"Suspiciously short narration for {lang}")
    if text_only:
        path = Path(tempfile.gettempdir()) / f"{slug}-{lang}-narration.txt"
        path.write_text(text)
        print(f"{lang}: {len(text.split())} spoken words, {path}")
        return
    target = ROOT / "public/audio" / f"{slug}-{lang}.mp3"
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".mp3.part")
    try:
        await edge_tts.Communicate(text, VOICES[lang]).save(str(temporary))
        audio = MP3(temporary)
        if audio.info.length < 60:
            raise ValueError(f"Suspiciously short audio for {lang}: {audio.info.length}s")
        audio.add_tags()
        audio.tags.add(TIT2(encoding=3, text=title))
        audio.tags.add(TPE1(encoding=3, text="Sealnotfound"))
        audio.tags.add(TLAN(encoding=3, text=LANGUAGES[lang]))
        audio.tags.add(TXXX(encoding=3, desc="voice", text=VOICES[lang]))
        audio.tags.add(TXXX(encoding=3, desc="narration-sha256", text=hashlib.sha256(text.encode()).hexdigest()))
        audio.save()
        temporary.replace(target)
        print(f"{lang}: {VOICES[lang]}, {audio.info.length:.1f}s, {target.stat().st_size} bytes", flush=True)
    finally:
        temporary.unlink(missing_ok=True)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", nargs="?")
    parser.add_argument("--langs", nargs="+", choices=VOICES, default=list(VOICES))
    parser.add_argument("--text-only", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check()
    elif not args.slug or not re.fullmatch(r"[a-z0-9-]+", args.slug):
        parser.error("Provide a lowercase article slug")
    else:
        await asyncio.gather(*(generate(args.slug, lang, args.text_only) for lang in args.langs))


if __name__ == "__main__":
    asyncio.run(main())
