/* Anonymous counts with GoatCounter: page visits, plays, downloads and WhatsApp taps.
   Visits from a shared WhatsApp link show "whatsapp" as where they came from.
   No cookies and no personal details. While CODE is empty, nothing is loaded or sent.
   CODE is the first part of your GoatCounter address: CODE.goatcounter.com */
(function () {
  var CODE = "chalosunoji";
  if (!CODE) return;
  // The page name without "?ref=whatsapp": GoatCounter reads that part as where the visitor came from.
  window.goatcounter = { path: location.pathname || "/" };
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://gc.zgo.at/count.js";
  s.setAttribute("data-goatcounter", "https://" + CODE + ".goatcounter.com/count");
  document.body.appendChild(s);

  function file(address) { return address.split("#")[0].split("/").pop().replace(/\.(html|mp3)$/, ""); }
  function count(what, name) {
    if (window.goatcounter && window.goatcounter.count)
      window.goatcounter.count({ path: what + "/" + name, title: what + ": " + name, event: true });
  }
  var whatsapp = document.querySelector("a.wa"), download = document.querySelector("a[download]"), audio = document.querySelector("audio");
  if (whatsapp) whatsapp.addEventListener("click", function () { count("whatsapp", file(location.pathname) || "home"); });
  if (download) download.addEventListener("click", function () { count("download", file(download.href)); });
  var played = {}; // each audio counts once per visit to the page
  if (audio) audio.addEventListener("play", function () {
    var name = file(audio.src);
    if (!played[name]) { played[name] = true; count("play", name); }
  });
})();
