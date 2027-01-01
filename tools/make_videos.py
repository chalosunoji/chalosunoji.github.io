#!/usr/bin/env python3
"""Make the YouTube cards, videos and upload text for चलो सुनो जी (Chalo Suno Ji).

    python3 make_videos.py              everything, for every audio
    python3 make_videos.py W01 P03      only these audios
    python3 make_videos.py --no-video   only the cards and upload text

Titles, teasers and categories are read from the website's category pages, and the
full-quality audio from the folder above (the website has smaller copies).

Pictures come from art/CODE.svg. To use your own instead, add art/CODE.png or
.jpg (800 x 1080 or the same shape); it takes priority over the drawing.

Needs Google Chrome (draws the cards) and ffmpeg (brew install ffmpeg).
Writes cards/*.png, videos/*.mp4 and upload_text.txt next to this script.
"""
import html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

# The website's address, ending in "/". If it changes, edit it here and run:
# make_videos.py --no-video
SITE_URL = "https://chalosunoji.github.io/"

DISCLAIMER_HI = "ऑडियो, लिखी बातें और चित्र AI ऐप्स से बने हैं। इनमें ग़लतियाँ हो सकती हैं।"
DISCLAIMER_EN = "Audio, text and images by AI apps. There may be errors."

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "website"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
# One playlist each, and the letter of new codes on it. wonders.html also has the old T01 and L01.
PAGES = {"planet": "P", "body": "B", "environment": "E", "wonders": "W", "earth": "G"}
# Courses: lessons in order, for Class 8 and up. Not in "Naye audio" or the home page's random pick,
# and hidden on the website until the first lesson is added.
COURSES = {"earth"}
COLOURS = {"P": "#4fc3a1", "B": "#ff8a80", "E": "#9ccc65", "T": "#b39ddb", "L": "#ffb74d", "W": "#64b5f6", "G": "#d7a86e"}

CARD = """<!DOCTYPE html><html lang="hi"><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{width:1920px;height:1080px;overflow:hidden;background:#0f1b33;color:#f4f7fb;position:relative;
 font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI",sans-serif}
.art{position:absolute;right:0;top:0;width:800px;height:1080px;object-fit:cover}
.brand{position:absolute;left:80px;top:64px;display:flex;align-items:center;gap:34px;font-size:54px;font-weight:700;color:#c3cde0}
.brand img{height:118px}
.mid{position:absolute;left:80px;top:200px;width:980px;height:610px;display:flex;flex-direction:column;justify-content:center}
.cat{color:COLOUR;font-size:50px;font-weight:600;margin-bottom:22px}
h1{font-size:SIZEpx;line-height:1.36;font-weight:700;text-wrap:balance}
.ai{position:absolute;left:80px;bottom:64px;width:1020px;font-size:27px;line-height:1.5;color:#dbe3f0}
</style><body>
<img class="art" src="ART" alt="">
<p class="brand"><img src="LOGO" alt="">चलो सुनो जी</p>
<div class="mid"><p class="cat">CATEGORY</p><h1>TITLE</h1></div>
<p class="ai">DISC_HI<br><span lang="en">DISC_EN</span></p>
</body></html>"""


def grab(pattern, text, where):
    m = re.search(pattern, text, re.S)
    if not m:
        sys.exit(f"Could not read {where}")
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()


def episodes(only):
    """Every audio on the website, read from the playlists on the category pages."""
    found = []
    for name in PAGES:
        t = (SITE / f"{name}.html").read_text(encoding="utf-8")
        category = grab(r"<h1>(.*?)</h1>", t, f"title of {name}.html")
        for row in re.findall(r'<a class="play".*?</a>', t, re.S):
            stem = grab(r'href="audio/(.+?)\.mp3"', row, f"audio name in {name}.html")
            found.append(dict(code=stem[:3], stem=stem, page=name, group=PAGES[name], category=category,
                              title=grab(r'class="t">(.*?)</b>', row, f"title of {stem}"),
                              teaser=grab(r'class="q">(.*?)</span>', row, f"question of {stem}")))
    return [e for e in sorted(found, key=lambda e: e["code"]) if not only or e["code"] in only]


def make_card(ep, out):
    found = [p for ext in ("png", "jpg", "jpeg", "webp", "svg") for p in [HERE / "art" / f"{ep['code']}.{ext}"] if p.exists()]
    if not found:
        sys.exit(f"Missing picture: art/{ep['code']}.svg (or .png / .jpg)")
    category, title = ep["category"], ep["title"]
    lesson = re.match(re.escape(category) + r" \d+(?=: )", title)  # "Earth Sciences 2: ...": the number goes in the small heading
    if lesson:
        category, title = lesson[0], title[lesson.end() + 2:]
    n = len(title)
    size = 124 if n <= 27 else 108 if n <= 45 else 88
    page = CARD
    for k, v in {"COLOUR": COLOURS.get(ep["group"], "#ffc145"), "SIZE": str(size), "ART": found[0].as_uri(), "LOGO": (HERE / "logo_white.png").as_uri(),
                 "CATEGORY": html.escape(category), "TITLE": html.escape(title),
                 "DISC_HI": DISCLAIMER_HI, "DISC_EN": DISCLAIMER_EN}.items():
        page = page.replace(k, v)
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "card.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        "--force-device-scale-factor=1", "--window-size=1920,1080",
                        f"--screenshot={out}", src.as_uri()],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not out.exists():
        sys.exit(f"Chrome did not draw {out.name}")


def make_video(ep, card, out):
    # full-quality original: in "audios" on Kokil's Mac, beside the work folder on GitHub
    found = sorted(p for d in (HERE.parent / "audios", HERE.parent) for p in d.glob(f"{ep['code']}*.mp3"))
    if len(found) != 1:
        sys.exit(f"Expected one original audio starting {ep['code']}, found {len(found)}")
    audio = found[0]
    info = subprocess.run([FFMPEG, "-hide_banner", "-i", str(audio)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info).groups()
    seconds = int(h) * 3600 + int(m) * 60 + float(s)
    part = out.with_suffix(".part.mp4")  # renamed only when complete
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-loop", "1", "-framerate", "24", "-i", str(card), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-t", f"{seconds:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "18",
                    "-g", "240", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(part)], check=True)
    part.replace(out)


def roman_title(title):
    """The Roman Hindi title, from the website's roman.js. A title in English, like "Earth Sciences", stays as it is."""
    if not re.search(r"[\u0900-\u097F]", title):
        return title
    pairs = dict(re.findall(r'^\s*"(.+?)": "(.+?)",?$', (SITE / "roman.js").read_text(encoding="utf-8"), re.M))
    roman = pairs.get(title) or (pairs.get(title.rstrip("?"), "") + "?" if title.endswith("?") else "")
    if len(roman) < 2:
        sys.exit(f"No Roman title in roman.js for: {title}")
    return roman


def upload_text(ep):
    # The title is in Roman Hindi; the Hindi-script title is the description's first line.
    # The code stays at the end of the title: 4_add_youtube_links.py --find looks for it.
    hindi = f"{ep['title']} | चलो सुनो जी Chalo Suno Ji | {ep['code']}"
    title = f"{roman_title(ep['title'])} | Chalo Suno Ji | {ep['code']}"
    if len(title) > 100:
        sys.exit(f"{ep['code']}: YouTube title is over 100 characters")
    notes = SITE / "notes" / f"{ep['code']}.txt"  # a lesson's own description, with its credit and references
    about = notes.read_text(encoding="utf-8").strip() if notes.exists() else ep["teaser"]
    link = f"सुनो या डाउनलोड करो: {SITE_URL}{ep['page']}.html#{ep['code']}\n\n" if SITE_URL else ""
    return f"""===== {ep['stem']}.mp4 =====
TITLE
{title}

PLAYLIST
{ep['category']}

DESCRIPTION
{hindi}

{roman_title(ep['title'])}

{about}

{link}सबके लिए मुफ़्त। केवल ऑडियो, वीडियो में एक स्थिर चित्र है।

{DISCLAIMER_HI}
{DISCLAIMER_EN}
"""


def main():
    args = sys.argv[1:]
    video = "--no-video" not in args
    only = {a.upper() for a in args if not a.startswith("--")}
    if video and not FFMPEG:
        sys.exit("ffmpeg is not installed. Run: brew install ffmpeg")
    eps = list(episodes(only))
    if not eps or only - {e["code"] for e in eps}:
        sys.exit("No page found for: " + ", ".join(sorted(only - {e["code"] for e in eps})))
    (HERE / "cards").mkdir(exist_ok=True)
    (HERE / "videos").mkdir(exist_ok=True)
    for ep in eps:
        card = HERE / "cards" / f"{ep['stem']}.png"
        make_card(ep, card)
        if video:
            make_video(ep, card, HERE / "videos" / f"{ep['stem']}.mp4")
        print("done", ep["stem"], flush=True)
    (HERE / "upload_text.txt").write_text("\n\n".join(upload_text(e) for e in episodes(None)), encoding="utf-8")


if __name__ == "__main__":
    main()
