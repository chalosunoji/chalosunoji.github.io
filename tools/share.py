#!/usr/bin/env python3
"""WhatsApp button and link previews on every page.

    python3 tools/share.py      after changing any title or question (safe to rerun)

Reads each page's title and question, and the Roman Hindi from roman.js. The
"Add a new audio" form runs this by itself. Preview pictures are img/share/CODE.jpg.
"""
import html, re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
URL = "https://chalosunoji.github.io/"
CATEGORIES = ["planet", "body", "environment", "time", "life", "wonders"]


def update(path):
    t = path.read_text(encoding="utf-8")
    roman = dict(re.findall(r'^\s*"(.+?)": "(.+?)",?$', (ROOT / "roman.js").read_text(encoding="utf-8"), re.M))
    say = lambda s: roman.get(s) or (roman[s[:-1]] + "?" if s.endswith("?") and s[:-1] in roman else s)
    title, line = (html.unescape(re.search(p, t, re.S)[1]) for p in (r"<h1>(.*?)</h1>", r'<p class="lead">(.*?)</p>'))
    rel = path.relative_to(ROOT).as_posix()
    if path.stem == "index":
        link, picture, head, about = URL, "img/share/home.jpg", "Chalo Suno Ji | चलो सुनो जी", "Bachchon ke liye muft Hindi audio. Suno aur socho!"
        message = f"🎧 चलो सुनो जी\nChalo Suno Ji\n\nबच्चों के लिए मुफ़्त हिंदी ऑडियो:\n{link}"
    else:
        link, head, about = URL + rel, f"{say(title)} | Chalo Suno Ji", say(line)
        picture = f"img/{path.stem}.jpg" if path.stem in CATEGORIES else f"img/share/{path.stem[:3]}.jpg"
        message = f"🎧 {title}\n{say(title)}\n\n{link}"
    if not (ROOT / picture).exists():
        raise RuntimeError(f"missing {picture}")
    tags = [("type", "website"), ("site_name", "Chalo Suno Ji"), ("title", head), ("description", about), ("url", link), ("image", URL + picture)]
    t = re.sub(r'<meta property="og:[^>]*>\n', "", t)
    t = t.replace('<link rel="icon"', "".join(f'<meta property="og:{k}" content="{html.escape(v)}">\n' for k, v in tags) + '<link rel="icon"', 1)
    t = re.sub(r'(<a class="wa" href=")[^"]*', lambda m: m[1] + "https://wa.me/?text=" + quote(message), t)
    path.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    pages = [ROOT / "index.html", *(ROOT / f"{c}.html" for c in CATEGORIES), *sorted((ROOT / "listen").glob("*.html"))]
    for p in pages:
        update(p)
    print(len(pages), "pages updated")
