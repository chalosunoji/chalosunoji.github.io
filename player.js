/* Category pages: one player for the whole list. Tap a row to play it, tap again to pause.
   The next audio starts by itself. An address like body.html#B07 opens with that audio ready.
   Must come after roman.js, because it copies the titles in the script being shown. */
(function () {
  var rows = [].slice.call(document.querySelectorAll("a.play"));
  var box = document.getElementById("player"), audio = document.querySelector("audio");
  if (!rows.length || !box || !audio) return;
  var get = function (id) { return document.getElementById(id); }, now = rows[0];

  function words() {
    get("now").innerHTML = now.querySelector(".t").innerHTML; // seen and heard text, see roman.js
    get("about").innerHTML = now.querySelector(".q").innerHTML;
    var title = now.querySelector(".t .seen") || now.querySelector(".t");
    if ("mediaSession" in navigator && window.MediaMetadata)
      navigator.mediaSession.metadata = new MediaMetadata({
        title: title.textContent, artist: "Chalo Suno Ji",
        artwork: [{ src: get("picture").src, sizes: "600x600", type: "image/jpeg" }]
      });
  }
  function choose(row) {
    now = row;
    rows.forEach(function (r) {
      if (r === row) r.setAttribute("aria-current", "true"); else r.removeAttribute("aria-current");
    });
    get("picture").src = row.querySelector("img").getAttribute("src").replace(".jpg", "_big.jpg");
    audio.src = get("download").href = row.getAttribute("href");
    get("size").textContent = " (MP3, " + row.getAttribute("data-mb") + " MB)";
    var video = row.getAttribute("data-youtube");
    get("youtube").hidden = !video;
    if (video) get("youtube").href = "https://www.youtube.com/watch?v=" + video;
    words();
  }
  function start() {
    var p = audio.play();
    if (p && p.catch) p.catch(function () {}); // the player itself shows that it has not started
  }
  function move(step) {
    var next = rows[rows.indexOf(now) + step];
    if (next) { choose(next); start(); }
  }
  function tap(row) {
    if (row === now && !audio.paused) { audio.pause(); return; }
    if (row !== now) choose(row);
    start();
  }
  function fromAddress() {
    var code = location.hash.slice(1).toUpperCase();
    return code && rows.filter(function (r) { return r.getAttribute("href").indexOf("audio/" + code + "_") === 0; })[0];
  }

  rows.forEach(function (row) {
    row.setAttribute("role", "button");
    row.addEventListener("click", function (e) { e.preventDefault(); tap(row); });
    row.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); tap(row); } });
  });
  audio.addEventListener("ended", function () { move(1); });
  ["play", "pause"].forEach(function (what) {
    audio.addEventListener(what, function () { document.body.classList.toggle("playing", !audio.paused); });
  });
  if ("mediaSession" in navigator) try {
    navigator.mediaSession.setActionHandler("nexttrack", function () { move(1); });
    navigator.mediaSession.setActionHandler("previoustrack", function () { move(-1); });
  } catch (e) {}
  window.addEventListener("hashchange", function () { var r = fromAddress(); if (r && r !== now) choose(r); });
  get("script-switch").addEventListener("click", words);
  choose(fromAddress() || now);
  box.hidden = false;
})();
