#!/usr/bin/env python3
"""WhatsApp button and link preview on the home page and the six category pages.
The shared link ends in ?ref=whatsapp, so GoatCounter shows "whatsapp" as where those visitors came from.

    python3 tools/share.py      after changing any title or description (safe to rerun)

The "Add a new audio" form runs this by itself. DESCRIPTION is the catchy text
of each playlist; code/5_make_whatsapp.py uses the same one.
"""
import html, re, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_videos as mv

ROOT = Path(__file__).resolve().parent.parent
DESCRIPTION = {
    "planet": "Himalaya kaise bana? Gehre samandar ke andhere mein kaun rehta hai? Chalo, dharti ke raaz sunein!",
    "body": "Kya aankhon ke bina bhi duniya dekhi ja sakti hai? Jo dikhta hai, kya wahi sach hai? Chalo, apne dimag ke raaz kholein!",
    "environment": "Janwar aisa kya jaante hain jo hum nahin jaante? Plastic hamare khoon tak kaise pahuncha? Chalo, suno aur socho!",
    "time": "Kya dimag waqt mein aage-peeche ja sakta hai? Chalo, dimag ki time machine mein baithein!",
    "life": "Kya hum bahut tez bhaag rahe hain? Chalo, zara ruk kar sunein.",
    "wonders": "Seb laal dikhta hai. Par kya woh sach mein laal hai? Chalo, pata karein!",
}


def message(page, category, titles, link):
    """The WhatsApp message for one playlist: description, names, one link."""
    n = f"{len(titles)} mazedaar Hindi audio" if len(titles) > 1 else "Mazedaar Hindi audio"
    names = "\n".join(f"⭐ {t}" for t in titles)
    return f"🎧 *{category}*\n{DESCRIPTION[page]}\n\n{n}, bilkul muft:\n{names}\n\n▶️ Yahan suno: {link}"


def update(path, eps):
    t = path.read_text(encoding="utf-8")
    if path.stem == "index":
        link, picture, head, about = mv.SITE_URL, "img/share/home.jpg", "Chalo Suno Ji | चलो सुनो जी", "Bachchon ke liye muft Hindi audio. Suno aur socho!"
        text = ("🎧 *Chalo Suno Ji*\nHimalaya kaise bana? Kya laal seb sachmuch laal hai? Chalo, suno aur socho!\n\n"
                "Bachchon ke liye mazedaar Hindi audio, bilkul muft:\n"
                + "\n".join(f"⭐ {c}" for c in dict.fromkeys(mv.roman_title(e["category"]) for p in DESCRIPTION for e in eps if e["page"] == p))
                + f"\n\n▶️ Yahan suno: {link}?ref=whatsapp")
    else:
        mine = [e for e in eps if e["page"] == path.stem]
        category = mv.roman_title(mine[0]["category"])
        link, picture, head, about = f"{mv.SITE_URL}{path.name}", f"img/{path.stem}.jpg", f"{category} | Chalo Suno Ji", DESCRIPTION[path.stem]
        text = message(path.stem, category, [mv.roman_title(e["title"]) for e in mine], link + "?ref=whatsapp")
    if not (ROOT / picture).exists():
        raise RuntimeError(f"missing {picture}")
    tags = [("type", "website"), ("site_name", "Chalo Suno Ji"), ("title", head), ("description", about), ("url", link), ("image", mv.SITE_URL + picture)]
    t = re.sub(r'<meta property="og:[^>]*>\n', "", t)
    t = t.replace('<link rel="icon"', "".join(f'<meta property="og:{k}" content="{html.escape(v)}">\n' for k, v in tags) + '<link rel="icon"', 1)
    t, n = re.subn(r'(<a class="wa" href=")[^"]*', lambda m: m[1] + "https://wa.me/?text=" + quote(text), t)
    if n != 1:
        raise RuntimeError(f"WhatsApp button not found in {path.name}")
    path.write_text(t, encoding="utf-8")


def update_all():
    mv.SITE = ROOT
    eps = list(mv.episodes(None))
    for name in ["index", *DESCRIPTION]:
        update(ROOT / f"{name}.html", eps)


if __name__ == "__main__":
    update_all()
    print("7 pages updated")
