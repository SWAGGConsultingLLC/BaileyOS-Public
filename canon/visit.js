(function () {
  var VISIT = "https://baileyos-app.vercel.app/api/canon/visit";
  var TOTAL = "https://baileyos-app.vercel.app/api/canon/total";

  function skipPrivacy() {
    return navigator.doNotTrack === "1" || navigator.globalPrivacyControl === true;
  }

  function send(category) {
    if (skipPrivacy()) return;
    var body = JSON.stringify({ category: category });
    try {
      if (navigator.sendBeacon) {
        var blob = new Blob([body], { type: "application/json" });
        if (navigator.sendBeacon(VISIT, blob)) return;
      }
    } catch (err) {}
    try {
      fetch(VISIT, {
        method: "POST",
        body: body,
        headers: { "Content-Type": "application/json" },
        keepalive: true,
        mode: "cors"
      });
    } catch (err) {}
  }

  function isDownload(href) {
    return /\/canon\/downloads\//.test(href) || /\.(pdf|txt|zip)(?:[?#]|$)/i.test(href);
  }

  var path = location.pathname || "";
  var category = path.indexOf("/canon/app") !== -1 ? "canon_app" : "canon_reader";
  send(category);

  document.addEventListener("click", function (event) {
    var node = event.target;
    var link = node && node.closest ? node.closest("a") : null;
    if (!link) return;
    var href = link.getAttribute("href") || "";
    if (isDownload(href)) send("canon_download");
  }, true);

  var totalLine = document.getElementById("canon-open-total");
  var earlier = document.getElementById("canon-earlier-log");
  var earlierList = document.getElementById("canon-earlier-books");
  if (!totalLine && !earlier) return;

  fetch(TOTAL, { mode: "cors" }).then(function (res) {
    if (!res.ok) throw new Error("total");
    return res.json();
  }).then(function (data) {
    if (totalLine && typeof data.total === "number" && typeof data.since === "string") {
      var since = data.since === "2027-01-01" ? "January 1, 2027" : data.since;
      totalLine.textContent = "Opened " + data.total + " times since " + since;
      totalLine.hidden = false;
    }
    var rows = Array.isArray(data.earlierByBook) ? data.earlierByBook : [];
    if (!earlier || !earlierList || !rows.length) return;
    earlierList.replaceChildren();
    rows.forEach(function (row) {
      if (!row || typeof row.book !== "string" || typeof row.count !== "number") return;
      var item = document.createElement("li");
      item.textContent = row.book + ": " + row.count;
      earlierList.appendChild(item);
    });
    if (earlierList.children.length) earlier.hidden = false;
  }).catch(function () {
    if (totalLine) totalLine.hidden = true;
    if (earlier) earlier.hidden = true;
  });
})();
