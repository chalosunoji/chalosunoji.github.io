/* Anonymous counts with GoatCounter: page visits, plays, downloads and WhatsApp taps.
   No cookies and no personal details. While CODE is empty, nothing is loaded or sent.
   CODE is the first part of your GoatCounter address: CODE.goatcounter.com */
(function () {
  var CODE = "chalosunoji";
  if (!CODE) return;
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://gc.zgo.at/count.js";
  s.setAttribute("data-goatcounter", "https://" + CODE + ".goatcounter.com/count");
  document.body.appendChild(s);

  var name = location.pathname.split("/").pop().replace(".html", "") || "home";
  function count(what) {
    if (window.goatcounter && window.goatcounter.count)
      window.goatcounter.count({ path: what + "/" + name, title: what + ": " + name, event: true });
  }
  var whatsapp = document.querySelector("a.wa");
  if (whatsapp) whatsapp.addEventListener("click", function () { count("whatsapp"); });
  var download = document.querySelector("a[download]"), audio = document.querySelector("audio");
  if (download) download.addEventListener("click", function () { count("download"); });
  if (audio) audio.addEventListener("play", function once() {
    audio.removeEventListener("play", once);
    count("play");
  });
})();
