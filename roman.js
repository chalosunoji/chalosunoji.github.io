/* Switch the whole site between Devanagari and Roman Hindi.
   The pages are written in Devanagari; this shows the Roman text below by default
   and remembers a switch to Hindi script on this device only. New Hindi text needs a line here. */
(function () {
  var ROMAN = {
    "चलो सुनो": "Chalo Suno",
    "आप यहाँ हैं": "Aap yahan hain",
    "आज क्या सुनोगे?": "Aaj kya sunoge?",
    "नीचे से कुछ भी चुनो और सुनो।": "Neeche se kuch bhi chuno aur suno.",
    "कोई भी एक सुनाओ": "Koi bhi ek sunao",
    "सबके लिए मुफ़्त। कोई विज्ञापन नहीं। कोई रजिस्ट्रेशन नहीं।": "Sabke liye muft. Koi vigyapan nahin. Koi registration nahin.",
    "अब यह सुनो": "Ab yeh suno",
    "डाउनलोड करो": "Download karo",
    "यूट्यूब पर सुनो": "YouTube par suno",
    "ऑडियो नहीं चल रहा? नीचे से डाउनलोड करो।": "Audio nahin chal raha? Neeche se download karo.",

    "धरती के राज़": "Dharti ke raaz",
    "शरीर और दिमाग़ की दुनिया": "Shareer aur dimag ki duniya",
    "प्रकृति और हम": "Prakriti aur hum",
    "वक़्त का खेल": "Waqt ka khel",
    "ज़िंदगी के सवाल": "Zindagi ke sawaal",
    "हैरान करने वाले सवाल": "Hairaan karne wale sawaal",
    "धरती, पहाड़, समंदर, नदियाँ और जंगल।": "Dharti, pahaad, samandar, nadiyan aur jungle.",
    "हम कैसे देखते, सुनते और सोचते हैं?": "Hum kaise dekhte, sunte aur sochte hain?",
    "जानवर, आसमान और हमारी प्रकृति।": "Janwar, aasmaan aur hamari prakriti.",
    "वक़्त और दिमाग़ की बातें।": "Waqt aur dimag ki baatein.",
    "ज़रा रुककर सोचो।": "Zara ruk kar socho.",
    "जो दिखता है, क्या वही सच है?": "Jo dikhta hai, kya wahi sach hai?",

    "आवाज़ से देखने वाले दिमाग का विज्ञान": "Awaaz se dekhne wale dimag ka vigyan",
    "आँखों के बिना दुनिया देखने का विज्ञान": "Aankhon ke bina duniya dekhne ka vigyan",
    "प्रकाश और हमारा जीवन": "Prakash aur hamara jeevan",
    "क्या दिमाग़ हमें सच दिखाता है?": "Kya dimag humein sach dikhata hai?",
    "मन में तस्वीर कैसे बनती है?": "Mann mein tasveer kaise banti hai?",
    "रोज़ की ज़िंदगी में केमिस्ट्री": "Roz ki zindagi mein chemistry",
    "बिना देखे दिमाग़ की सुपरपावर": "Bina dekhe dimag ki superpower",
    "जानवरों के सुपर सेंस से अंतरिक्ष तक": "Janwaron ke super sense se antariksh tak",
    "इंसानी ख़ून तक पहुँचा प्लास्टिक": "Insaani khoon tak pahuncha plastic",
    "प्लास्टिक हमारे शरीर के अंदर कैसे पहुँचा?": "Plastic hamare shareer ke andar kaise pahuncha?",
    "जब प्रकृति को सँभलने का वक़्त न मिले": "Jab prakriti ko sambhalne ka waqt na mile",
    "क्या प्रकृति को भी आराम चाहिए?": "Kya prakriti ko bhi aaram chahiye?",
    "भागती ज़िंदगी में ज़रा रुकना": "Bhaagti zindagi mein zara rukna",
    "लावे से इंसानों तक: धरती की कहानी": "Lave se insaanon tak: dharti ki kahani",
    "पृथ्वी की अंदरूनी परतें और हिमालय": "Prithvi ki andarooni partein aur Himalaya",
    "महाद्वीपों की टक्कर से कैसे बना हिमालय": "Mahadweepon ki takkar se kaise bana Himalaya",
    "गहरे समंदर के अनोखे जीव": "Gehre samandar ke anokhe jeev",
    "नदियों और जंगलों का गुप्त नेटवर्क": "Nadiyon aur junglon ka gupt network",
    "वक़्त और दिमाग की टाइम मशीन": "Waqt aur dimag ki time machine",
    "क्या लाल सेब सचमुच लाल है": "Kya laal seb sachmuch laal hai",

    "क्या हम आवाज़ से भी देख सकते हैं?": "Kya hum awaaz se bhi dekh sakte hain?",
    "क्या आँखों के बिना भी दुनिया देखी जा सकती है?": "Kya aankhon ke bina bhi duniya dekhi ja sakti hai?",
    "रोशनी क्या है? हमें इसकी ज़रूरत क्यों है?": "Roshni kya hai? Humein iski zaroorat kyon hai?",
    "जो हम देखते और सुनते हैं, क्या वह सच में वैसा ही है?": "Jo hum dekhte aur sunte hain, kya woh sach mein waisa hi hai?",
    "आँखें बंद करो और एक सेब सोचो। क्या वह दिखा?": "Aankhein band karo aur ek seb socho. Kya woh dikha?",
    "हमारे आस-पास चीज़ें हर दिन बदलती हैं। कैसे?": "Hamare aas-paas cheezein har din badalti hain. Kaise?",
    "बिना देखे दिमाग़ क्या-क्या कर सकता है?": "Bina dekhe dimag kya-kya kar sakta hai?",
    "कुछ जानवर वह जान लेते हैं जो हम नहीं जान पाते। कैसे?": "Kuch janwar woh jaan lete hain jo hum nahin jaan paate. Kaise?",
    "क्या हम बहुत तेज़ भाग रहे हैं? ज़रा रुककर सुनो।": "Kya hum bahut tez bhaag rahe hain? Zara ruk kar suno.",
    "धरती पहले आग जैसी गरम थी। फिर हम यहाँ कैसे आए?": "Dharti pehle aag jaisi garam thi. Phir hum yahan kaise aaye?",
    "हमारे पैरों के नीचे, ज़मीन के अंदर क्या है?": "Hamare pairon ke neeche, zameen ke andar kya hai?",
    "इतना ऊँचा हिमालय कैसे बना?": "Itna ooncha Himalaya kaise bana?",
    "गहरे समंदर में बहुत अँधेरा है। वहाँ जीव कैसे रहते हैं?": "Gehre samandar mein bahut andhera hai. Wahan jeev kaise rehte hain?",
    "नदियाँ और जंगल आपस में कैसे जुड़े हैं?": "Nadiyan aur jungle aapas mein kaise jude hain?",
    "क्या दिमाग़ वक़्त में आगे-पीछे जा सकता है?": "Kya dimag waqt mein aage-peeche ja sakta hai?",
    "सेब लाल दिखता है। पर क्या वह सच में लाल है?": "Seb laal dikhta hai. Par kya woh sach mein laal hai?",

    "संपर्क:": "Sampark:",
    "सभी ऑडियो": "Sabhi audio",
    "से बने हैं। लिखी हुई बातें और चित्र": "se bane hain. Likhi hui baatein aur chitra",
    "ऐप्स से बने हैं।": "apps se bane hain.",
    "सुनो और बाँटो, पर बेचो मत।": "Suno aur baanto, par becho mat."
  };
  var map = {}, k;
  for (k in ROMAN) map[k.normalize("NFC")] = ROMAN[k];

  function roman(text) {
    return text.split(" | ").map(function (part) {
      var s = part.trim().normalize("NFC");
      var tail = /^(.*?)(\?| \(MP3.*\)| CURIOUS MINDS)$/.exec(s);
      var out = map[s] || (tail && map[tail[1]] && map[tail[1]] + tail[2]);
      return out ? part.replace(part.trim(), out) : part;
    }).join(" | ");
  }

  var button = document.getElementById("script-switch");
  var HINDI = /[\u0900-\u097F]/, items = [], on = false;
  var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), node;
  while ((node = walker.nextNode())) {
    if (HINDI.test(node.data) && !button.contains(node) && node.parentNode.nodeName !== "SCRIPT")
      items.push({ node: node, hindi: node.data });
  }
  var labelled = [].slice.call(document.querySelectorAll("[aria-label]")).map(function (el) {
    return { el: el, hindi: el.getAttribute("aria-label") };
  });
  var title = document.title;

  function show(useRoman) {
    on = useRoman;
    items.forEach(function (i) { i.node.data = on ? roman(i.hindi) : i.hindi; });
    labelled.forEach(function (i) { i.el.setAttribute("aria-label", on ? roman(i.hindi) : i.hindi); });
    document.title = on ? roman(title) : title;
    document.documentElement.lang = on ? "hi-Latn" : "hi";
    button.lang = on ? "hi" : "en";
    button.textContent = on ? "हिंदी अक्षरों में पढ़ो" : "Hindi in English letters";
  }
  button.addEventListener("click", function () {
    show(!on);
    try { localStorage.setItem("script", on ? "roman" : "hindi"); } catch (e) {}
  });
  var saved;
  try { saved = localStorage.getItem("script"); } catch (e) {}
  show(saved !== "hindi"); // Roman Hindi unless Hindi script was chosen
  button.hidden = false;
})();
