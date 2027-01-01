#!/usr/bin/env python3
"""WhatsApp button and link preview on the home page and every category page,
and the "Naye audio" page (new.html): the newest audios, copied from their category pages.
The shared link ends in ?ref=whatsapp, so GoatCounter shows "whatsapp" as where those visitors came from.

    python3 tools/share.py      after changing any title or description (safe to rerun)

The "Add a new audio" form runs this by itself. DESCRIPTION is the catchy text
of each playlist; code/5_make_whatsapp.py uses the same one.
"""
import html, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_videos as mv

ROOT = Path(__file__).resolve().parent.parent
DESCRIPTION = {
    "planet": "Himalaya kaise bana? Gehre samandar ke andhere mein kaun rehta hai? Chalo, dharti ke raaz sunein!",
    "body": "Kya aankhon ke bina bhi duniya dekhi ja sakti hai? Jo dikhta hai, kya wahi sach hai? Chalo, apne dimag ke raaz kholein!",
    "environment": "Janwar aisa kya jaante hain jo hum nahin jaante? Plastic hamare khoon tak kaise pahuncha? Chalo, suno aur socho!",
    "wonders": "Kya laal seb sach mein laal hai? Kya dimag waqt mein aage-peeche ja sakta hai? Chalo, bade sawaal poochhein!",
    "earth": "Patthar dharti ki kahani kaise sunaate hain? Hawa, paani aur mitti ko kaise bachayein? Aathvin kaksha se, Hindi mein Earth Sciences ka course!",
    "new": "Chalo Suno Ji ke sabse naye audio! Suno aur socho.",
}
NEWEST = 6  # how many audios new.html keeps


def message(page, category, titles, link):
    """The WhatsApp message for one playlist: description, names, one link."""
    n = f"{len(titles)} mazedaar Hindi audio" if len(titles) > 1 else "Mazedaar Hindi audio"
    names = "\n".join(f"⭐ {t}" for t in titles)
    return f"🎧 *{category}*\n{DESCRIPTION[page]}\n\n{n}, bilkul muft:\n{names}\n\n▶️ Yahan suno: {link}"


def newest(add=None):
    """Rebuild the rows of new.html from the category pages, with `add` (a code) at the top.
    Returns its audios, newest first."""
    mv.SITE = ROOT
    path = ROOT / "new.html"
    t = path.read_text(encoding="utf-8")
    codes = re.findall(r'<a class="play" href="audio/([A-Z]\d\d)_', t)
    if add and not any(mv.PAGES[p] == add[0] for p in mv.COURSES):
        codes = [add] + [c for c in codes if c != add]
    rows = {}
    for page in [p for p in mv.PAGES if p not in mv.COURSES]:
        for row in re.findall(r'^ *<li><a class="play".*?</li>\n', (ROOT / f"{page}.html").read_text(encoding="utf-8"), re.S | re.M):
            rows[re.search(r'href="audio/([A-Z]\d\d)_', row)[1]] = row
    codes = [c for c in codes if c in rows][:NEWEST]
    t, n = re.subn(r'(<ul class="playlist"[^>]*>\n).*?( *</ul>)', lambda m: m[1] + "".join(rows[c] for c in codes) + m[2], t, count=1, flags=re.S)
    if n != 1:
        raise RuntimeError("playlist not found in new.html")
    path.write_text(t, encoding="utf-8")
    eps = {e["code"]: e for e in mv.episodes(None)}
    strip(codes[:4])
    return [eps[c] for c in codes]


def strip(codes):
    """img/new.jpg, the home page's picture for new.html: the newest pictures side by side."""
    out, note = ROOT / "img" / "new.jpg", ROOT / "img" / "new.txt"  # new.txt: which ones it shows
    if note.exists() and note.read_text().split() == codes and out.exists():
        return
    if not mv.FFMPEG:
        print("ffmpeg not found, so img/new.jpg was not updated")
        return
    ins = [a for c in codes for a in ("-i", str(ROOT / "img" / f"{c}_big.jpg"))]
    tiles = "".join(f"[{i}]scale=360:360[t{i}];" for i in range(len(codes)))
    subprocess.run([mv.FFMPEG, "-y", "-loglevel", "error", *ins, "-filter_complex",
                    tiles + "".join(f"[t{i}]" for i in range(len(codes))) + f"hstack=inputs={len(codes)}" if len(codes) > 1 else "[0]scale=360:360",
                    "-frames:v", "1", "-q:v", "4", str(out)], check=True)
    note.write_text(" ".join(codes) + "\n")


def update(path, eps, new=None):
    t = path.read_text(encoding="utf-8")
    if path.stem == "index":
        link, picture, head, about = mv.SITE_URL, "img/share/home.jpg", "Chalo Suno Ji | चलो सुनो जी", "Bachchon ke liye muft Hindi audio. Suno aur socho!"
        text = ("🎧 *Chalo Suno Ji*\nHimalaya kaise bana? Kya laal seb sachmuch laal hai? Chalo, suno aur socho!\n\n"
                "Bachchon ke liye mazedaar Hindi audio, bilkul muft:\n"
                + "\n".join(f"⭐ {c}" for c in dict.fromkeys(mv.roman_title(e["category"]) for p in DESCRIPTION for e in eps if e["page"] == p))
                + f"\n\n▶️ Yahan suno: {link}?ref=whatsapp")
    else:
        mine = new if path.stem == "new" else [e for e in eps if e["page"] == path.stem]
        category = mv.roman_title(mv.grab(r"<h1>(.*?)</h1>", t, f"title of {path.name}"))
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
    # The Courses section is hidden until a course has a lesson.
    hide = "" if any(e["page"] in mv.COURSES for e in eps) else " hidden"
    t, n = re.subn(r'(<(?:div|nav)[^>]* class="(?:cats )?courses")(?: hidden)?>', lambda m: m[1] + hide + ">", t)
    if n != 1:
        raise RuntimeError(f"Courses section not found in {path.name}")
    path.write_text(t, encoding="utf-8")


def update_all(add=None):
    mv.SITE = ROOT
    eps = list(mv.episodes(None))
    new = newest(add)
    for name in ["index", *DESCRIPTION]:
        update(ROOT / f"{name}.html", eps, new)
    return len(DESCRIPTION) + 1


if __name__ == "__main__":
    print(update_all(), "pages updated")
