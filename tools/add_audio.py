#!/usr/bin/env python3
"""Add one audio to the website from the "Add a new audio" form.

    add_audio.py EVENT.json OUT     (run by .github/workflows/new-audio.yml)

Takes the one audio and one picture in inbox/, and writes the page, pictures,
links and Roman Hindi text. OUT gets the video, thumbnail and reply.md.
If something needs fixing, OUT/problem.md says what, and the site is unchanged.
"""
import html, json, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_videos as mv
import share

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/chalosunoji/chalosunoji.github.io"
AUDIO = {".mp3", ".m4a", ".wav", ".aac", ".ogg"}
PICTURE = {".png", ".jpg", ".jpeg", ".webp"}
# form choice: (code letter, category page)
CATEGORIES = {
    "Dharti ke raaz": ("P", "planet"), "Shareer aur dimag ki duniya": ("B", "body"),
    "Prakriti aur hum": ("E", "environment"), "Waqt ka khel": ("T", "time"),
    "Zindagi ke sawaal": ("L", "life"), "Hairaan karne wale sawaal": ("W", "wonders"),
}
LABELS = ["Category", "Title in Hindi", "Title in English letters",
          "One-line question in Hindi", "One-line question in English letters"]
HINDI = re.compile(r"[\u0900-\u097F]")


class Problem(Exception):
    """Something the person filling in the form can fix."""


def answers(body):
    parts = re.split(r"^### (.+?)\s*$", (body or "").replace("\r", ""), flags=re.M)
    got = dict(zip(parts[1::2], parts[2::2]))
    out = []
    for label in LABELS:
        v = unicodedata.normalize("NFC", got.get(label, ""))
        v = re.sub(r'["\\<>`]', "", v).replace("|", ",")  # these would break a page or the script
        v = " ".join(v.split())
        if not v or v == "_No response_":
            raise Problem(f'"{label}" is empty. Please edit the form and fill it in.')
        out.append(v)
    cat, *pairs = out
    if cat not in CATEGORIES:
        raise Problem(f"The category was not recognised: {cat}")
    for i, what in ((0, "title"), (2, "question")):
        hi, en = pairs[i], pairs[i + 1]
        if HINDI.search(en) and not HINDI.search(hi):
            pairs[i], pairs[i + 1] = en, hi  # typed in each other's box
        elif HINDI.search(en):
            raise Problem(f"The {what} in English letters has Hindi script in it.")
        elif not HINDI.search(hi):
            raise Problem(f"The Hindi {what} is not in Hindi script.")
    return [cat] + pairs


def one_file(kinds, what, example):
    files = [p for p in sorted((ROOT / "inbox").iterdir()) if p.suffix.lower() in kinds]
    if not files:
        raise Problem(f"There is no {what} in the [upload folder]({REPO}/tree/main/inbox). "
                      f"Please [upload one]({REPO}/upload/main/inbox) ({example}).")
    if len(files) > 1:
        raise Problem(f"There is more than one {what} in the [upload folder]({REPO}/tree/main/inbox): "
                      + ", ".join(p.name for p in files) + ". Please delete the ones you don't want.")
    return files[0]


def ffmpeg(*args):
    return subprocess.run([mv.FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *map(str, args)],
                          capture_output=True).returncode == 0


def sub1(pattern, new, text):
    text, n = re.subn(pattern, lambda m: new, text, count=1, flags=re.S)
    if n != 1:
        raise RuntimeError(f"page layout has changed: {pattern}")
    return text


def main(event, out):
    cat, title, title_en, line, line_en = answers(json.loads(Path(event).read_text(encoding="utf-8"))["issue"]["body"])
    letter, cat_page = CATEGORIES[cat]
    room = 100 - len(f" | चलो सुनो जी Chalo Suno Ji | {letter}00")
    if len(title) > room:
        raise Problem(f"The Hindi title is too long for YouTube. It has {len(title)} characters and can have {room}.")
    audio = one_file(AUDIO, "audio", "MP3, M4A or WAV")
    picture = one_file(PICTURE, "picture", "PNG or JPG")

    listen = ROOT / "listen"
    pages = {p.stem: p.read_text(encoding="utf-8") for p in sorted(listen.glob("*.html"))}
    heading = lambda t: html.unescape(re.search(r"<h1>(.*?)</h1>", t, re.S)[1])
    for stem, text in pages.items():
        if unicodedata.normalize("NFC", heading(text)) == title:
            raise Problem(f"An audio with this title is already on the website: {mv.SITE_URL}listen/{stem}.html")
    same = [s for s in pages if s[0] == letter]
    code = f"{letter}{max(int(s[1:3]) for s in same) + 1:02d}"
    plain = unicodedata.normalize("NFKD", title_en).encode("ascii", "ignore").decode()
    words = re.findall(r"[A-Za-z0-9]+", plain.replace("'", ""))[:7]
    if not words:
        raise Problem("The title in English letters has no letters in it.")
    stem = "_".join([code] + [w[0].upper() + w[1:] for w in words])

    # Media first: if a file is unusable, no page has been touched yet.
    work = out / "work"
    (work / "y" / "art").mkdir(parents=True)
    mp3, thumb = work / "site.mp3", work / "site.jpg"
    if not ffmpeg("-i", audio, "-map", "0:a:0", "-ac", "1", "-b:a", "64k", "-map_metadata", "-1",
                  "-metadata", f"title={title}", "-metadata", "artist=चलो सुनो जी", mp3):
        raise Problem(f"The audio could not be opened: {audio.name}. Please upload it again as an MP3.")
    art = work / "y" / "art" / f"{code}.png"
    big = work / "big.jpg"
    square = lambda n: f"scale={n}:{n}:force_original_aspect_ratio=increase,crop={n}:{n}"
    if not (ffmpeg("-i", picture, "-frames:v", "1", "-vf", square(240), "-q:v", "4", thumb)
            and ffmpeg("-i", picture, "-frames:v", "1", "-vf", square(600), "-q:v", "5", big)
            and ffmpeg("-i", picture, "-frames:v", "1", art)):
        raise Problem(f"The picture could not be opened: {picture.name}. Please upload it again as a PNG or JPG.")

    # The new page is a copy of the newest one in the same category.
    page = pages[same[-1]]
    e = lambda s: html.escape(s, quote=False)
    page = sub1(r"<title>.*?</title>", f"<title>{e(title)} | चलो सुनो जी</title>", page)
    page = sub1(r"<h1>.*?</h1>", f"<h1>{e(title)}</h1>", page)
    page = sub1(r'<p class="lead">.*?</p>', f'<p class="lead">{e(line)}</p>', page)
    page = sub1(r'src="\.\./img/\w+_big\.jpg"', f'src="../img/{code}_big.jpg"', page)
    page = sub1(r'src="\.\./audio/[^"]+"', f'src="../audio/{stem}.mp3"', page)
    mb = max(1, round(mp3.stat().st_size / 1e6))
    page = sub1(r'<a class="btn" href="[^"]+" download>.*?</a>',
                f'<a class="btn" href="../audio/{stem}.mp3" download>डाउनलोड करो (MP3, {mb} MB)</a>', page)
    page = sub1(r'(?: *<!-- CHANGE: the YouTube link of this audio -->\n)? *<a class="btn quiet" [^>]*>',
                '      <!-- CHANGE: the YouTube link of this audio -->\n'
                '      <a class="btn quiet" href="https://www.youtube.com/" hidden rel="noopener">', page)
    others = [s for s in pages if s[0] != letter]
    nexts = [same[-1], others[sum(map(ord, stem)) % len(others)]]
    page = sub1(r'(<ul class="next"[^>]*>).*?</ul>', '<ul class="next" aria-labelledby="next">\n' + "".join(
        f'      <li><a href="{s}.html"><img src="../img/{s[:3]}.jpg" width="240" height="240" alt="" loading="lazy">'
        f'<span>{e(heading(pages[s]))}</span></a></li>\n' for s in nexts) + "    </ul>", page)

    cat_file, index, roman = ROOT / f"{cat_page}.html", ROOT / "index.html", ROOT / "roman.js"
    cat_text = cat_file.read_text(encoding="utf-8")
    door = re.search(r'<a class="(d-\w+)" href="listen/', cat_text)[1]
    item = (f'      <li><a class="{door}" href="listen/{stem}.html"><img src="img/{code}.jpg" width="240" height="240" '
            f'alt="" loading="lazy"><span>{e(title)}</span></a></li>\n')
    cat_text = re.sub(r'(<ul class="doors audios">.*?)(    </ul>)', lambda m: m[1] + item + m[2], cat_text, count=1, flags=re.S)
    index_text = sub1(r'"\s*\];', f'",\n    "{stem}"\n  ];', index.read_text(encoding="utf-8"))
    roman_text = roman.read_text(encoding="utf-8")
    known = {unicodedata.normalize("NFC", k) for k in re.findall(r'^\s*"(.+?)": "', roman_text, re.M)}
    add = "".join(f',\n    "{h}": "{r}"' for h, r in {title: title_en, line: line_en}.items() if h not in known)
    roman_text = sub1(r'"\s*\};\s*var map', f'"{add}\n  }};\n  var map', roman_text)
    if stem not in cat_text:
        raise RuntimeError("category page layout has changed")

    (listen / f"{stem}.html").write_text(page, encoding="utf-8")
    cat_file.write_text(cat_text, encoding="utf-8")
    index.write_text(index_text, encoding="utf-8")
    roman.write_text(roman_text, encoding="utf-8")
    shutil.copy(mp3, ROOT / "audio" / f"{stem}.mp3")
    shutil.copy(thumb, ROOT / "img" / f"{code}.jpg")
    shutil.copy(big, ROOT / "img" / f"{code}_big.jpg")

    # The video, from the same script that made the first ones.
    shutil.copy(Path(mv.__file__).parent / "logo_white.png", work / "y")
    shutil.copy(audio, work / f"{code}.mp3")  # ffmpeg reads the content, not the name
    mv.HERE, mv.SITE = (work / "y").resolve(), ROOT
    ep = next(mv.episodes({code}))
    card = (work / "y" / "card.png").resolve()
    mv.make_card(ep, card)
    mv.make_video(ep, card, out / f"{stem}.mp4")
    if not ffmpeg("-i", card, "-q:v", "3", out / f"{stem}.jpg"):
        raise RuntimeError("thumbnail failed")
    (ROOT / "img" / "share").mkdir(exist_ok=True)
    if not ffmpeg("-i", card, "-vf", "scale=1200:675", "-pix_fmt", "yuvj420p", "-q:v", "4", ROOT / "img" / "share" / f"{code}.jpg"):
        raise RuntimeError("link preview picture failed")
    share.update(listen / f"{stem}.html")
    text = mv.upload_text(ep)
    yt_title = re.search(r"TITLE\n(.*)", text)[1]
    description = text.split("DESCRIPTION\n", 1)[1].strip()
    audio.unlink()
    picture.unlink()
    files = f"{REPO}/releases/download/{code}"
    (out / "code").write_text(code)
    (out / "stem").write_text(stem)
    (out / "reply.md").write_text(f"""## Done: {e(title)}

**On the website:** {mv.SITE_URL}listen/{stem}.html
If the page does not open yet, try again in 10 minutes.

## For YouTube

1. [Download the video]({files}/{stem}.mp4)
2. [Download the thumbnail picture]({files}/{stem}.jpg)
3. Upload the video at https://studio.youtube.com with the title and description below.
4. Put it in the playlist: {ep['category']}

**Title**

```
{yt_title}
```

**Description**

```
{description}
```
""", encoding="utf-8")


if __name__ == "__main__":
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    try:
        main(sys.argv[1], out)
    except Problem as p:
        (out / "problem.md").write_text(f"""## This needs a small fix

{p}

When that is done, write **retry** in the comment box on this page and click **Comment**.
""", encoding="utf-8")
        print("needs fixing:", p)
