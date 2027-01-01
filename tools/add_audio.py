#!/usr/bin/env python3
"""Add one audio to the website from the "Add a new audio" form.

    add_audio.py EVENT.json OUT     (run by .github/workflows/new-audio.yml)

Takes the one audio and one picture in inbox/, and adds it to its category's playlist, with
pictures and Roman Hindi text. OUT gets the video, thumbnail and reply.md.
If something needs fixing, OUT/problem.md says what, and the site is unchanged.
"""
import html, json, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_videos as mv
import share

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/chalosunoji/chalosunoji.github.io"
AUDIO = {".mp3", ".m4a", ".wav", ".aac", ".ogg", ".mp4", ".m4v", ".mov", ".webm"}  # only the sound of a video is used
PICTURE = {".png", ".jpg", ".jpeg", ".webp"}
# form choice: (code letter, category page)
CATEGORIES = {
    "Dharti ke raaz": ("P", "planet"), "Shareer aur dimag ki duniya": ("B", "body"),
    "Prakriti aur hum": ("E", "environment"), "Hairaan karne wale bade sawaal": ("W", "wonders"),
    "Earth Sciences": ("G", "earth"),  # a course: see COURSES in make_videos.py
}
OLD_CATEGORIES = {"Waqt ka khel", "Zindagi ke sawaal", "Hairaan karne wale sawaal"}  # merged into the last one
LABELS = ["Category", "Title in Hindi", "Title in English letters",
          "One-line question in Hindi", "One-line question in English letters"]
NOTES = "Text for the YouTube description"  # optional, kept in notes/CODE.txt
HINDI = re.compile(r"[\u0900-\u097F]")
# For the reply's YouTube steps
DRIVE = "My Drive > BS NOTEBOOK 8.10.26 > Youtube upload"
AUDIENCE = "Yes, it's made for kids"
COURSE_AUDIENCE = "No, it's not made for kids"  # courses are for Class 8 and up, age 13+
PROBLEMS_PROMPT = ("This is a transcript of a Hindi audio for children aged 10 and up. Pick 6 to 10 questions it answers. "
                   "Write each on its own line as the time the answer starts, then the question in simple Roman Hindi, "
                   "like: 1:17 Patta hara kyon dikhta hai? Use only times that appear in the transcript. "
                   "Keep it under 800 characters in total.")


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
    if cat in OLD_CATEGORIES:
        cat = "Hairaan karne wale bade sawaal"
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


def notes(body, course):
    """The optional text for the YouTube description. A lesson needs it, for its credit and references."""
    got = re.search(rf"^### {NOTES}\s*\n(.*)\Z", body.replace("\r", ""), re.M | re.S)
    text = unicodedata.normalize("NFC", re.sub(r"[<>`]", "", got[1])).strip() if got else ""
    if text == "_No response_":
        text = ""
    if course and not text:
        raise Problem(f'"{NOTES}" is empty. A lesson needs it, for the thank-you and the references. '
                      "Please edit the form and paste it from the lesson's **2_website_form.txt**.")
    if len(text) > 4000:
        raise Problem(f'"{NOTES}" is too long. It has {len(text)} characters and can have 4000.')
    return text


def one_file(kinds, what, example):
    (ROOT / "inbox").mkdir(exist_ok=True)  # it may have been deleted by hand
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


def youtube_steps(stem, code, ep, text, drive_extra="", publish_extra=""):
    """The reply's Google Drive and YouTube steps, with the title and description to copy."""
    files = f"{REPO}/releases/download/{code}"
    yt_title = re.search(r"TITLE\n(.*)", text)[1]
    description = text.split("DESCRIPTION\n", 1)[1].strip()
    return f"""## Step 1: Save the two files in Google Drive

{drive_extra}1. Download the video: [{stem}.mp4]({files}/{stem}.mp4)
2. Download the thumbnail picture: [{stem}.jpg]({files}/{stem}.jpg)
3. Open https://drive.google.com and go to **{DRIVE}**.
4. Put the video in the folder **02 Videos**. (Drag it in, or click **New**, then **File upload**.)
5. Put the thumbnail in the folder **03 Thumbnails**.

## Step 2: Upload to YouTube

1. Open https://studio.youtube.com. At the top right, check that the channel is **Chalo Suno Ji**.
2. Click **Create** (top right), then **Upload videos**, then **Select files**. Choose the video **{stem}.mp4**.

**Page 1: Details**

3. **Title (required):** YouTube puts the file name here. Delete it all. Then copy the **Title** from the bottom of this page (the copy button is at the right of the grey box) and paste it here.
4. **Description:** copy the **Description** from the bottom of this page and paste it here.
5. **Thumbnail:** click **Upload file** and choose **{stem}.jpg**.
6. **Playlists:** click it, tick **{ep['category']}** (if it is not there, click **New playlist** and make it), then click **Done**.
7. **Audience:** choose **{COURSE_AUDIENCE if ep["page"] in mv.COURSES else AUDIENCE}**.
8. Click **Show more**. **AI use:** choose **{'Yes' if ep['page'] in mv.COURSES else 'No'}**. **Category:** choose **Education**, and **Type:** **Concept overview**. Leave **Problems** empty, or see the end of this page.
9. Click **Next**.

**Page 2: Video elements.** Change nothing. Click **Next**.

**Page 3: Checks.** Wait for "No issues found". Click **Next**.

**Page 4: Visibility**

10. Choose **Public**, then click **Publish**. If YouTube says the video is still processing, click **Publish anyway**.
11. That's all. Within a few hours the website finds the video by itself and shows its YouTube button.

{publish_extra}**Title**

```
{yt_title}
```

**Description**

```
{description}
```

<details><summary><b>Optional: questions with times (Problems)</b></summary>

Do this after publishing.

1. Open the video on YouTube. Under it, click **...more**, then **Show transcript**. Select all of the transcript and copy it.
2. Open https://gemini.google.com or ChatGPT. Paste this request, then the transcript:

```
{PROBLEMS_PROMPT}
```

3. In YouTube Studio, open the video, click **Show more**, and paste the answer into **Problems**. Click **Save**.
</details>
"""


def which_audio(body, comment, label, what):
    """The audio a replace or delete form is about: its code (like P05) in the form, or else in the comment."""
    mv.SITE = ROOT
    eps = {ep["code"]: ep for ep in mv.episodes(None)}
    got = re.search(rf"^### {label}\s*\n(.*?)(?=^### |\Z)", body.replace("\r", ""), re.M | re.S)
    for text in ((got[1] if got else ""), comment or ""):
        # also finds it in a file name like E05_Plastic.mp3, or a link like planet.html#P05
        codes = {c for c in re.findall(r"(?<![A-Z0-9])([A-Z]\d\d)(?!\d)", text.upper()) if c in eps}
        if len(codes) == 1:
            return eps[codes.pop()]
    raise Problem(f"Which audio should be {what}? Its code (such as P05) was not found. "
                  "Write **retry** and the code in the comment box, like this: **retry P05**, and click **Comment**.")


def main(event, out):
    event = json.loads(Path(event).read_text(encoding="utf-8"))
    body, comment = event["issue"]["body"] or "", (event.get("comment") or {}).get("body", "")
    if re.search(r"^### Audio to replace", body, re.M):
        return replace(which_audio(body, comment, "Audio to replace", "replaced"), out)
    if re.search(r"^### Audio to delete", body, re.M):
        return delete(which_audio(body, comment, "Audio to delete", "deleted"), body, out)
    cat, title, title_en, line, line_en = answers(body)
    letter, cat_page = CATEGORIES[cat]
    course = cat_page in mv.COURSES
    about = notes(body, course)
    room = 100 - len(f" | Chalo Suno Ji | {letter}00")  # the YouTube title is the one in English letters
    if len(title_en) > room:
        raise Problem(f"The title in English letters is too long for YouTube. It has {len(title_en)} characters and can have {room}.")
    audio = one_file(AUDIO, "audio", "MP3, MP4 or WAV")
    picture = one_file(PICTURE, "picture", "PNG or JPG")

    mv.SITE = ROOT
    eps = list(mv.episodes(None))
    for ep in eps:
        if unicodedata.normalize("NFC", ep["title"]) == title:
            raise Problem(f"An audio with this title is already on the website: {mv.SITE_URL}{ep['page']}.html#{ep['code']}")
    code = f"{letter}{max([int(ep['code'][1:]) for ep in eps if ep['code'][0] == letter], default=0) + 1:02d}"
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
        raise Problem(f"The audio could not be opened: {audio.name}. If it is a video, check that it has sound. Or upload it again as an MP3.")
    art = work / "y" / "art" / f"{code}.png"
    big = work / "big.jpg"
    square = lambda n: f"scale={n}:{n}:force_original_aspect_ratio=increase,crop={n}:{n}"
    if not (ffmpeg("-i", picture, "-frames:v", "1", "-vf", square(240), "-q:v", "4", thumb)
            and ffmpeg("-i", picture, "-frames:v", "1", "-vf", square(600), "-q:v", "5", big)
            and ffmpeg("-i", picture, "-frames:v", "1", art)):
        raise Problem(f"The picture could not be opened: {picture.name}. Please upload it again as a PNG or JPG.")

    # A new row at the end of the category's playlist.
    e = lambda s: html.escape(s, quote=False)
    cat_file, index, roman = ROOT / f"{cat_page}.html", ROOT / "index.html", ROOT / "roman.js"
    mb = max(1, round(mp3.stat().st_size / 1e6))
    row = (f'      <li><a class="play" href="audio/{stem}.mp3" data-mb="{mb}"><img src="img/{code}.jpg" width="240" height="240" alt="" loading="lazy">'
           f'<span><span class="sr">सुनो:</span> <b class="t">{e(title)}</b> <span class="q">{e(line)}</span></span></a></li>\n')
    cat_text, n = re.subn(r'(<ul class="playlist".*?)( *</ul>)', lambda m: m[1] + row + m[2], cat_file.read_text(encoding="utf-8"), count=1, flags=re.S)
    if n != 1:
        raise RuntimeError("category page layout has changed")
    index_text = index.read_text(encoding="utf-8")
    if not course:  # lessons are in order, so none is picked at random
        index_text = sub1(r'"\s*\];', f'",\n    "{cat_page}.html#{code}"\n  ];', index_text)
    roman_text = roman.read_text(encoding="utf-8")
    known = {unicodedata.normalize("NFC", k) for k in re.findall(r'^\s*"(.+?)": "', roman_text, re.M)}
    add = "".join(f',\n    "{h}": "{r}"' for h, r in {title: title_en, line: line_en}.items() if h not in known)
    roman_text = sub1(r'"\s*\};\s*var map', f'"{add}\n  }};\n  var map', roman_text)

    cat_file.write_text(cat_text, encoding="utf-8")
    index.write_text(index_text, encoding="utf-8")
    roman.write_text(roman_text, encoding="utf-8")
    shutil.copy(mp3, ROOT / "audio" / f"{stem}.mp3")
    shutil.copy(thumb, ROOT / "img" / f"{code}.jpg")
    shutil.copy(big, ROOT / "img" / f"{code}_big.jpg")
    if about:
        (ROOT / "notes" / f"{code}.txt").write_text(about + "\n", encoding="utf-8")

    # The video, from the same script that made the first ones.
    shutil.copy(Path(mv.__file__).parent / "logo_white.png", work / "y")
    shutil.copy(audio, work / f"{code}.mp3")  # ffmpeg reads the content, not the name
    mv.HERE, mv.SITE = (work / "y").resolve(), ROOT
    ep = mv.episodes({code})[0]
    card = (work / "y" / "card.png").resolve()
    mv.make_card(ep, card)
    mv.make_video(ep, card, out / f"{stem}.mp4")
    if not ffmpeg("-i", card, "-q:v", "3", out / f"{stem}.jpg"):
        raise RuntimeError("thumbnail failed")
    share.update_all(add=code)  # also puts it at the top of new.html
    text = mv.upload_text(ep)
    audio.unlink()
    picture.unlink()
    (out / "code").write_text(code)
    (out / "stem").write_text(stem)
    (out / "reply.md").write_text(f"""## Done: {e(title)}

**On the website:** {mv.SITE_URL}{cat_page}.html#{code}
If the new audio is not there yet, try again in 10 minutes.

{youtube_steps(stem, code, ep, text)}""", encoding="utf-8")


def replace(ep, out):
    """A new version of an audio already on the website: same title, code and page."""
    code, stem = ep["code"], ep["stem"]
    audio = one_file(AUDIO, "audio", "MP3, MP4 or WAV")
    pictures = [p for p in sorted((ROOT / "inbox").iterdir()) if p.suffix.lower() in PICTURE]
    if len(pictures) > 1:
        raise Problem("There is more than one picture in the upload folder. Leave one, or none to keep the old picture.")

    work = out / "work"
    (work / "y" / "art").mkdir(parents=True)
    mp3 = work / "site.mp3"
    if not ffmpeg("-i", audio, "-map", "0:a:0", "-ac", "1", "-b:a", "64k", "-map_metadata", "-1",
                  "-metadata", f"title={ep['title']}", "-metadata", "artist=चलो सुनो जी", mp3):
        raise Problem(f"The audio could not be opened: {audio.name}. If it is a video, check that it has sound. Or upload it again as an MP3.")
    square = lambda n: f"scale={n}:{n}:force_original_aspect_ratio=increase,crop={n}:{n}"
    if pictures:
        if not (ffmpeg("-i", pictures[0], "-frames:v", "1", "-vf", square(240), "-q:v", "4", work / "site.jpg")
                and ffmpeg("-i", pictures[0], "-frames:v", "1", "-vf", square(600), "-q:v", "5", work / "big.jpg")
                and ffmpeg("-i", pictures[0], "-frames:v", "1", work / "y" / "art" / f"{code}.png")):
            raise Problem(f"The picture could not be opened: {pictures[0].name}. Please upload it again as a PNG or JPG.")
    else:
        shutil.copy(ROOT / "img" / f"{code}_big.jpg", work / "y" / "art" / f"{code}.jpg")  # the old picture

    # The row: new size, and no YouTube button until the new video is up.
    page = ROOT / f"{ep['page']}.html"
    mb = max(1, round(mp3.stat().st_size / 1e6))
    text, n = re.subn(rf'(<a class="play" href="audio/{code}_[^"]*") data-mb="\d+"(?: data-youtube="[^"]*")?',
                      lambda m: f'{m[1]} data-mb="{mb}"', page.read_text(encoding="utf-8"))
    if n != 1:
        raise RuntimeError(f"{code}: row not found in {page.name}")
    page.write_text(text, encoding="utf-8")
    shutil.copy(mp3, ROOT / "audio" / f"{stem}.mp3")
    if pictures:
        shutil.copy(work / "site.jpg", ROOT / "img" / f"{code}.jpg")
        shutil.copy(work / "big.jpg", ROOT / "img" / f"{code}_big.jpg")
    share.update_all()  # new.html copies the row

    shutil.copy(Path(mv.__file__).parent / "logo_white.png", work / "y")
    shutil.copy(audio, work / f"{code}.mp3")
    mv.HERE, mv.SITE = (work / "y").resolve(), ROOT
    card = (work / "y" / "card.png").resolve()
    mv.make_card(ep, card)
    mv.make_video(ep, card, out / f"{stem}.mp4")
    if not ffmpeg("-i", card, "-q:v", "3", out / f"{stem}.jpg"):
        raise RuntimeError("thumbnail failed")
    audio.unlink()
    for p in pictures:
        p.unlink()
    (out / "code").write_text(code)
    (out / "stem").write_text(stem)
    e = lambda s: html.escape(s, quote=False)
    drive = (f"First delete the old **{stem}.mp4** from **02 Videos** and the old **{stem}.jpg** from **03 Thumbnails**, "
             "so there are no two files with the same name.\n\n")
    delete = f"""## Step 3: Delete the old video (only after the new one is published)

If you already uploaded the new video and deleted the old one, skip Steps 2 and 3.

- In YouTube Studio, click **Content** on the left. There are now two videos with **{code}** in the title. The old one has the older date.
- Point at the old one, click the three dots (**Options**), then **Delete forever**. Tick the box and click **Delete forever** again.
- If the old one had **Problems** with times, make them again for the new one: the times have changed.

"""
    steps = youtube_steps(stem, code, ep, mv.upload_text(ep), drive_extra=drive, publish_extra=delete)
    (out / "reply.md").write_text(f"""## Done: new version of {code}, {e(ep['title'])}

**On the website:** {mv.SITE_URL}{ep['page']}.html#{code}
If you still hear the old version, wait 10 minutes and reload the page.

{steps}""", encoding="utf-8")

def delete(ep, body, out):
    """Take an audio off the website for good."""
    if not re.search(r"^- \[[xX]\]", body, re.M):
        raise Problem("Please tick the box that says to delete it: click the three dots at the top right of the form, "
                      "then **Edit**, tick the box, and click **Update comment**.")
    code, stem, page = ep["code"], ep["stem"], ROOT / f"{ep['page']}.html"
    t, n = re.subn(rf'^ *<li><a class="play" href="audio/{code}_.*?</li>\n', "", page.read_text(encoding="utf-8"), count=1, flags=re.M | re.S)
    if n != 1:
        raise RuntimeError(f"{code}: row not found in {page.name}")
    if '<a class="play"' not in t:
        raise Problem(f"{code} is the only audio in its category, so it can't be deleted here. Please ask Kokil.")
    page.write_text(t, encoding="utf-8")
    index = ROOT / "index.html"
    t = re.sub(rf'\n\s*"{ep["page"]}\.html#{code}",?', "", index.read_text(encoding="utf-8"))
    index.write_text(re.sub(r",(\s*\];)", r"\1", t), encoding="utf-8")  # the last one has no comma
    for f in (ROOT / "audio" / f"{stem}.mp3", ROOT / "img" / f"{code}.jpg", ROOT / "img" / f"{code}_big.jpg", ROOT / "notes" / f"{code}.txt"):
        f.unlink(missing_ok=True)
    share.update_all()  # also takes it off new.html
    (out / "code").write_text(code)
    (out / "stem").write_text(stem)
    e = lambda s: html.escape(s, quote=False)
    (out / "reply.md").write_text(f"""## Done: {code}, {e(ep['title'])}, is deleted from the website

Within 10 minutes it is gone from {mv.SITE_URL}{ep['page']}.html

## On YouTube

1. Open https://studio.youtube.com and click **Content** on the left.
2. Point at the video with **{code}** in its title. Click the three dots (**Options**), then **Delete forever**.
3. Tick the box and click **Delete forever** again.

## In Google Drive

Delete **{stem}.mp4** from **02 Videos** and **{stem}.jpg** from **03 Thumbnails** in **{DRIVE}**.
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
