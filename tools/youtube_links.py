#!/usr/bin/env python3
"""Show the YouTube button for each audio whose video is on the channel.

    python3 tools/youtube_links.py     (run every 3 hours by .github/workflows/youtube-links.yml)

Reads the channel's newest 15 public videos. The code in a video's title (like P05) says
which audio it is. If two videos have the same code, the newer one wins: that is how a
replaced video takes over. Older videos keep the link they already have.
"""
import html, re, sys, time, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_videos as mv
import share

ROOT = Path(__file__).resolve().parent.parent
CHANNEL_ID = "UClQaKrFLT5uhtb-FfmWskpg"


def newest(feed, codes):
    """{code: video id}, the newest video for each code, from the channel's feed."""
    out = {}
    for vid, title in re.findall(r"<yt:videoId>(.*?)</yt:videoId>.*?<title>(.*?)</title>", feed, re.S):
        found = {c for c in re.findall(r"(?<![A-Z0-9])([A-Z]\d\d)(?!\d)", html.unescape(title)) if c in codes}
        if len(found) == 1:
            out.setdefault(found.pop(), vid)  # the feed lists the newest first
    return out


def apply(links):
    """Put each video id on its audio's row. Returns the codes that changed."""
    mv.SITE = ROOT
    pages = {ep["code"]: ROOT / f"{ep['page']}.html" for ep in mv.episodes(None)}
    changed = []
    for code, vid in sorted(links.items()):
        if code not in pages:
            continue
        old = pages[code].read_text(encoding="utf-8")
        new = re.sub(rf'(<a class="play" href="audio/{code}_[^"]*" data-mb="\d+")(?: data-youtube="[^"]*")?',
                     rf'\g<1> data-youtube="{vid}"', old, count=1)
        if new != old:
            pages[code].write_text(new, encoding="utf-8")
            changed.append(code)
    if changed:
        share.update_all()  # new.html copies the rows
    return changed


def fetch():
    """The channel's feed. YouTube sometimes says 503 for a moment, so it tries a few times."""
    for wait in (0, 20, 60, 120):
        time.sleep(wait)
        try:
            return urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}", timeout=30).read().decode()
        except OSError as err:
            print("YouTube did not answer:", err)
    return None


if __name__ == "__main__":
    mv.SITE = ROOT
    feed = fetch()
    if feed is None:
        sys.exit(print("Trying again next time.") or 0)  # not an error: no email to anyone
    changed = apply(newest(feed, {ep["code"] for ep in mv.episodes(None)}))
    print("YouTube button added or updated:", ", ".join(changed) if changed else "none")
