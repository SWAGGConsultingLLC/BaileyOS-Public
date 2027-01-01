(() => {
  const VISIT = "https://baileyos-app.vercel.app/api/canon/visit";
  function skipPrivacy() {
    return navigator.doNotTrack === "1" || navigator.globalPrivacyControl === true;
  }
  function sendVisit(category) {
    if (skipPrivacy()) return;
    const body = JSON.stringify({ category });
    try {
      if (navigator.sendBeacon) {
        const blob = new Blob([body], { type: "application/json" });
        if (navigator.sendBeacon(VISIT, blob)) return;
      }
    } catch (err) {}
    try {
      fetch(VISIT, {
        method: "POST",
        body,
        headers: { "Content-Type": "application/json" },
        keepalive: true,
        mode: "cors"
      });
    } catch (err) {}
  }
  sendVisit("canon_app");
  document.addEventListener("click", event => {
    const node = event.target;
    const link = node && node.closest ? node.closest("a") : null;
    if (!link) return;
    const href = link.getAttribute("href") || "";
    if (/\/canon\/downloads\//.test(href) || /\.(pdf|txt|zip)(?:[?#]|$)/i.test(href)) sendVisit("canon_download");
  }, true);

  const STORE = {
    place: "canon81.place",
    bookmarks: "canon81.bookmarks",
    settings: "canon81.settings"
  };
  const ALIASES = {
    "genesis": [1], "exodus": [2], "leviticus": [3], "numbers": [4], "deuteronomy": [5],
    "joshua": [6], "judges": [7], "ruth": [8],
    "samuel": [9], "1 samuel": [9, 0], "2 samuel": [9, 1], "i samuel": [9, 0], "ii samuel": [9, 1],
    "kings": [10], "1 kings": [10, 0], "2 kings": [10, 1], "i kings": [10, 0], "ii kings": [10, 1],
    "1 chronicles": [11], "2 chronicles": [12], "i chronicles": [11], "ii chronicles": [12],
    "enoch": [14], "henok": [14], "1 enoch": [14], "henok 1 enoch": [14], "book of enoch": [14],
    "ezra": [15, 0], "nehemiah": [15, 1], "ezra and nehemiah": [15],
    "1 esdras": [16, 0], "2 esdras": [16, 1], "ezra 2nd": [16], "ezra sutuel": [16],
    "tobit": [17], "judith": [18],
    "esther": [19], "additions to esther": [19, 1],
    "job": [22], "psalms": [23], "psalm": [23], "proverbs": [24],
    "wisdom": [26], "wisdom of solomon": [26], "ecclesiastes": [27],
    "song of solomon": [28], "song of songs": [28], "canticles": [28],
    "sirach": [29], "ecclesiasticus": [29],
    "isaiah": [30], "jeremiah": [31, 0], "lamentations": [31, 1], "baruch": [31, 2],
    "ezekiel": [32], "daniel": [33, 0], "prayer of azariah": [33, 1],
    "susanna": [33, 2], "bel and the dragon": [33, 3],
    "hosea": [34], "amos": [35], "micah": [36], "joel": [37], "obadiah": [38],
    "jonah": [39], "nahum": [40], "habakkuk": [41], "zephaniah": [42],
    "haggai": [43], "zechariah": [44], "malachi": [45],
    "matthew": [47], "mark": [48], "luke": [49], "john": [50], "acts": [51],
    "romans": [52], "1 corinthians": [53], "2 corinthians": [54],
    "galatians": [55], "ephesians": [56], "philippians": [57], "colossians": [58],
    "1 thessalonians": [59], "2 thessalonians": [60],
    "1 timothy": [61], "2 timothy": [62], "titus": [63], "philemon": [64],
    "hebrews": [65], "james": [66], "1 peter": [67], "2 peter": [68],
    "1 john": [69], "2 john": [70], "3 john": [71], "jude": [72],
    "revelation": [73], "revelation of john": [73]
  };
  const CHURCH_NAMES = {
    9: "I and II Samuel",
    10: "I and II Kings",
    11: "I Chronicles",
    12: "II Chronicles",
    13: "Jublee",
    14: "Enoch",
    15: "Ezra and Nehemia",
    20: "I Maccabees",
    21: "II and III Maccabees",
    25: "Tegsats (Reproof)",
    26: "Metsihafe Tibeb (the books of wisdom)",
    28: "The Song of Songs",
    29: "Book of Joshua the son of Sirac",
    46: "The Book of Josephas the Son of Bengorion",
    51: "The Acts",
    53: "I Corinthians",
    54: "II Corinthians",
    59: "I Thessalonians",
    60: "II Thessalonians",
    61: "I Timothy",
    62: "II Timothy",
    67: "I Peter",
    68: "II Peter",
    69: "I John",
    70: "II John",
    71: "III John",
    74: "The I book of Dominos",
    75: "The II book of Dominos",
    77: "Tizaz (the book of Herald)",
    78: "Gitsew",
    81: "The book of Clement"
  };
  const BOOK_NOTES = {
    12: "The church's printed Bibles often place the Prayer of Manasseh after 2 Chronicles. This edition has the King James 2 Chronicles only.",
    13: "Also called Jubilees or Kufale. No English text is available here yet.",
    14: "The church's English list calls this book Enoch. This edition uses the R. H. Charles 1913 translation from the Ethiopic.",
    16: "This edition uses the King James 1 and 2 Esdras. It is not a separate Ge'ez text of Ezra Sutuel.",
    20: "The church's English list says I Maccabees. This book is Ethiopic 1 Meqabyan, not the Greek 1 Maccabees.",
    21: "The church's English list says II and III Maccabees. This is Ethiopic 2 and 3 Meqabyan, counted as one book, not the Greek books of Maccabees.",
    24: "The King James Proverbs here includes chapters 25 to 31.",
    25: "In this canon Tegsat is Proverbs 25 to 31, counted as its own book. Those chapters are already inside book 24. Book 25 has no separate English text yet.",
    29: "The church's published Old Testament list places Sirach after Malachi, as book 45. This edition keeps Sirach as book 29, in Writings. The book is the same.",
    31: "This edition includes Jeremiah, Lamentations, and Baruch. The King James Baruch includes the Letter of Jeremiah as chapter 6. The Ethiopian Jeremiah tradition also keeps 4 Baruch, which is not included here.",
    46: "Also called Josippon or Joseph ben Gurion. No English text is available here yet.",
    66: "The church's published New Testament list places James after the letters of Peter and John. This edition keeps James as book 66, before 1 Peter. The book is the same.",
    74: "Also called Mashafa Kidan I, the First Book of the Covenant.",
    75: "Also called Mashafa Kidan II, the Second Book of the Covenant.",
    76: "Also called the Order of Zion.",
    77: "Also called Te'ezaz or the Book of Command.",
    81: "Ethiopic Clement, distinct from 1 Clement and 2 Clement."
  };

  const state = {
    books: [],
    divisions: [],
    has: new Set(),
    texts: new Map(),
    index: [],
    settings: { theme: "light", size: 18 },
    place: null,
    bookmarks: [],
    division: "All",
    deferredInstall: null,
    offlineReady: false,
    picked: null
  };

  const main = document.getElementById("main");
  const toastEl = document.getElementById("toast");
  const statusEl = document.getElementById("offline-status");

  function fold(text) {
    return String(text || "").normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
  }
  function verseParts(line, i) {
    if (line && typeof line === "object") return { n: String(line.n), t: line.t };
    return { n: String(i + 1), t: String(line) };
  }
  function bookOf(n) { return state.books.find(b => b.n === n); }
  function churchName(n) {
    const name = CHURCH_NAMES[n];
    const book = bookOf(n);
    if (!name || !book || fold(name) === fold(book.name)) return "";
    return name;
  }
  function translationCredit(n) {
    if (n === 14) return "R. H. Charles, 1913";
    return "King James Version";
  }
  function setHeader(home) {
    document.body.classList.toggle("home", home);
  }
  function sourceLine(data) {
    return String(data.source || "").replace(/\s*Public domain\.?\s*$/i, "").trim();
  }
  function hasText(n) { return state.has.has(n); }
  function loadJSON(key, fallback) {
    try { return JSON.parse(localStorage.getItem(key)) ?? fallback; }
    catch { return fallback; }
  }
  function saveJSON(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  }
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.remove("hidden");
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => toastEl.classList.add("hidden"), 1800);
  }
  function applySettings() {
    const theme = state.settings.theme === "dark" ? "dark" : "light";
    document.documentElement.dataset.theme = theme;
    const size = Math.min(28, Math.max(15, Number(state.settings.size) || 18));
    state.settings.size = size;
    document.documentElement.style.setProperty("--text-size", size + "px");
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#081422" : "#0b1c33");
  }
  function setNav(name) {
    document.querySelectorAll(".nav a").forEach(a => {
      if (a.dataset.nav === name) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  }
  function route() {
    const hash = location.hash.replace(/^#/, "") || "/";
    const parts = hash.split("/").filter(Boolean);
    return { hash, parts };
  }
  function go(path) {
    location.hash = path;
  }
  function refLabel(n, part, chapter, verse) {
    const book = bookOf(n);
    const data = state.texts.get(n);
    let name = book ? book.name : "Book " + n;
    if (data && data.parts.length > 1) name = data.parts[part].title;
    return name + " " + chapter + ":" + verse;
  }
  function remember(place) {
    state.place = place;
    saveJSON(STORE.place, place);
  }
  function bookmarkKey(item) {
    return [item.n, item.part, item.chapter, item.index].join(":");
  }
  function isBookmarked(item) {
    return state.bookmarks.some(b => bookmarkKey(b) === bookmarkKey(item));
  }

  async function fetchJSON(path) {
    const res = await fetch(path);
    if (!res.ok) throw new Error("Could not load " + path);
    return res.json();
  }
  async function loadText(n) {
    if (state.texts.has(n)) return state.texts.get(n);
    if (!hasText(n)) return null;
    const data = await fetchJSON("data/texts/" + n + ".json");
    state.texts.set(n, data);
    return data;
  }
  async function loadAllTexts() {
    await Promise.all([...state.has].map(n => loadText(n)));
    buildIndex();
  }
  function buildIndex() {
    const rows = [];
    for (const n of state.has) {
      const data = state.texts.get(n);
      if (!data) continue;
      data.parts.forEach((part, p) => {
        part.chapters.forEach((chapter, c) => {
          chapter.forEach((line, i) => {
            const item = verseParts(line, i);
            rows.push({
              n, part: p, chapter: c + 1, index: i, verse: item.n,
              text: item.t, folded: fold(item.t)
            });
          });
        });
      });
    }
    state.index = rows;
  }

  function parseReference(raw) {
    const text = fold(raw).replace(/[()]/g, " ").replace(/\s+/g, " ").trim();
    const match = text.match(/^(.+?)\s+(\d+)(?:\s*[:.]\s*([0-9]+[a-z]?|[a-z]))?$/);
    if (!match) return null;
    const name = match[1].trim();
    const chapter = Number(match[2]);
    const verse = match[3] || null;
    const names = Object.keys(ALIASES).sort((a, b) => b.length - a.length);
    let hit = ALIASES[name];
    if (!hit) {
      const found = names.find(alias => name === alias || name.endsWith(" " + alias));
      if (found) hit = ALIASES[found];
    }
    if (!hit) {
      const book = state.books.find(b => fold(b.name) === name);
      if (book) hit = [book.n];
    }
    if (!hit) return null;
    return { n: hit[0], part: hit[1] ?? 0, chapter, verse };
  }

  function searchAll(raw) {
    const ref = parseReference(raw);
    const needle = fold(raw);
    const hits = [];
    if (ref && hasText(ref.n)) {
      const data = state.texts.get(ref.n);
      const part = data && data.parts[ref.part];
      const chapter = part && part.chapters[ref.chapter - 1];
      if (chapter) {
        if (ref.verse) {
          chapter.forEach((line, i) => {
            const item = verseParts(line, i);
            if (fold(item.n) === fold(ref.verse)) {
              hits.push({ n: ref.n, part: ref.part, chapter: ref.chapter, index: i, verse: item.n, text: item.t, jump: true });
            }
          });
        } else {
          const item = verseParts(chapter[0], 0);
          hits.push({ n: ref.n, part: ref.part, chapter: ref.chapter, index: 0, verse: item.n, text: item.t, jump: true });
        }
      }
    }
    if (!needle) return hits;
    for (const row of state.index) {
      if (hits.length >= 80) break;
      if (!row.folded.includes(needle)) continue;
      if (hits.some(h => h.n === row.n && h.part === row.part && h.chapter === row.chapter && h.index === row.index)) continue;
      hits.push(row);
    }
    return hits;
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      toast("Verse copied");
    } catch {
      const area = document.createElement("textarea");
      area.value = text;
      document.body.appendChild(area);
      area.select();
      document.execCommand("copy");
      area.remove();
      toast("Verse copied");
    }
  }
  async function shareVerse(label, text) {
    const payload = label + "  " + text;
    if (navigator.share) {
      try {
        await navigator.share({ title: label, text: payload });
        return;
      } catch (err) {
        if (err && err.name === "AbortError") return;
      }
    }
    await copyText(payload);
    toast("Share is not available here. Verse copied.");
  }

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.entries(attrs).forEach(([k, v]) => {
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2).toLowerCase(), v);
        else if (v !== undefined && v !== null) node.setAttribute(k, v);
      });
    }
    (children || []).forEach(child => {
      if (child == null) return;
      node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
    });
    return node;
  }

  function renderHome() {
    setNav("home");
    setHeader(true);
    main.replaceChildren();
    const origin = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "Origin" }),
      el("p", { class: "muted", text: "This app is not affiliated with, published by, or endorsed by the church. 67 books here are the King James Version. 1 Enoch is the Charles translation from the Ethiopic. 13 books have no text yet." }),
      el("div", { class: "origin-actions" }, [
        el("a", { class: "btn", href: "#/origin", text: "About and origin" }),
        el("a", { class: "btn ghost", href: "#/credits", text: "Credits and sources" })
      ])
    ]);
    main.append(origin);
    const count = el("p", { class: "muted", text: state.has.size + " of " + state.books.length + " books have text here." });
    const enoch = bookOf(14);
    const hero = el("article", { class: "card hero-enoch" }, [
      el("p", { class: "kicker", text: "Book 14" }),
      el("h2", { text: enoch ? enoch.name : "Henok (1 Enoch)" }),
      el("p", { text: "108 chapters in the R. H. Charles translation, 1913." }),
      el("div", { class: "row-actions" }, [
        el("a", { class: "btn gold", href: "#/book/14", text: "Open Enoch" }),
        el("a", { class: "btn ghost", href: "#/read/14/0/1", text: "Chapter 1" })
      ])
    ]);
    main.append(hero);

    if (state.place && hasText(state.place.n)) {
      const book = bookOf(state.place.n);
      const resume = el("article", { class: "card" }, [
        el("p", { class: "kicker", text: "Continue" }),
        el("h2", { text: book.name }),
        el("p", { class: "muted", text: "Chapter " + state.place.chapter + (state.place.verse ? ", verse " + state.place.verse : "") }),
        el("div", { class: "row-actions" }, [
          el("a", {
            class: "btn",
            href: "#/read/" + state.place.n + "/" + state.place.part + "/" + state.place.chapter + (state.place.verse ? "/" + encodeURIComponent(state.place.verse) : ""),
            text: "Resume reading"
          })
        ])
      ]);
      main.append(resume);
    }

    const installCard = el("article", { class: "card", id: "install-card" });
    installCard.append(el("p", { class: "kicker", text: "Install" }));
    installCard.append(el("h2", { text: "Keep 81 Canon on this device" }));
    const installBtn = el("button", { class: "btn", type: "button", text: "Install", id: "install-btn" });
    installBtn.hidden = !state.deferredInstall;
    installBtn.onclick = async () => {
      if (!state.deferredInstall) return;
      state.deferredInstall.prompt();
      await state.deferredInstall.userChoice;
      state.deferredInstall = null;
      installBtn.hidden = true;
    };
    const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
    installCard.append(el("p", { class: "muted", text: ios
      ? "On iPhone, tap Share, then Add to Home Screen."
      : "On Android, use Install when the button appears. You can also use the browser menu and Add to Home screen." }));
    installCard.append(el("div", { class: "row-actions" }, [installBtn]));
    main.append(installCard);

    const shelf = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "Books" }),
      el("h2", { text: "Browse by division" }),
      count
    ]);
    const chips = el("div", { class: "chips" });
    ["All", ...state.divisions].forEach(name => {
      const chip = el("button", { class: "chip", type: "button", text: name === "All" ? "All 81" : name });
      chip.setAttribute("aria-pressed", String(state.division === name));
      chip.onclick = () => { state.division = name; go("#/books"); };
      chips.appendChild(chip);
    });
    shelf.append(chips);
    main.append(shelf);
  }

  function renderBooks() {
    setNav("books");
    setHeader(false);
    main.replaceChildren();
    const card = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "81 books" }),
      el("h2", { text: "The books" }),
      el("p", { class: "muted", text: "Books without an English text stay on the list and are marked not yet available." })
    ]);
    const chips = el("div", { class: "chips" });
    ["All", ...state.divisions].forEach(name => {
      const chip = el("button", { class: "chip", type: "button", text: name === "All" ? "All 81" : name });
      chip.setAttribute("aria-pressed", String((name === "All" ? "All" : name) === state.division));
      chip.onclick = () => { state.division = name === "All" ? "All" : name; renderBooks(); };
      chips.appendChild(chip);
    });
    card.append(chips);
    const list = el("ul", { class: "book-list" });
    state.books.filter(b => state.division === "All" || b.division === state.division).forEach(book => {
      const li = el("li");
      const btn = el("button", { class: "book-row" + (hasText(book.n) ? "" : " missing"), type: "button" });
      const names = el("span", { class: "names" }, [
        el("span", { class: "book-name", text: book.name })
      ]);
      const official = churchName(book.n);
      if (official) names.append(el("span", { class: "church-name", text: "Church list: " + official }));
      btn.append(
        el("span", { class: "num", text: String(book.n) }),
        names,
        el("span", { class: "div", text: hasText(book.n) ? book.division : "Not yet available" })
      );
      btn.onclick = () => go("#/book/" + book.n);
      li.append(btn);
      list.append(li);
    });
    card.append(list);
    main.append(card);
  }

  async function renderBook(n) {
    setNav("books");
    setHeader(false);
    const book = bookOf(n);
    main.replaceChildren();
    if (!book) {
      main.append(el("article", { class: "card" }, [el("p", { text: "That book is not in this collection." })]));
      return;
    }
    const card = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: book.division + " · book " + book.n }),
      el("h2", { text: book.name }),
      churchName(n) ? el("p", { class: "church-name", text: "Church list: " + churchName(n) }) : null,
      el("p", { class: "about", text: book.about }),
      BOOK_NOTES[n] ? el("p", { class: "muted", text: BOOK_NOTES[n] }) : null
    ]);
    if (!hasText(n)) {
      card.append(el("p", { text: "Text not yet available. No English text is included for this book yet." }));
      main.append(card);
      return;
    }
    const data = await loadText(n);
    card.append(el("p", { class: "muted", text: translationCredit(n) + ". " + sourceLine(data) }));
    if (data.note) card.append(el("p", { class: "muted", text: data.note }));
    data.parts.forEach((part, p) => {
      if (data.parts.length > 1) card.append(el("h3", { text: part.title, class: "chapter-title" }));
      const grid = el("div", { class: "chapter-grid" });
      part.chapters.forEach((_, i) => {
        const a = el("a", { href: "#/read/" + n + "/" + p + "/" + (i + 1), text: String(i + 1) });
        grid.append(a);
      });
      card.append(grid);
    });
    main.append(card);
  }

  function neighbor(n, part, chapter, dir) {
    const data = state.texts.get(n);
    if (!data) return null;
    let p = part;
    let c = chapter + dir;
    if (c >= 1 && c <= data.parts[p].chapters.length) return { part: p, chapter: c };
    p += dir;
    if (p < 0 || p >= data.parts.length) return null;
    return { part: p, chapter: dir > 0 ? 1 : data.parts[p].chapters.length };
  }

  async function renderRead(n, part, chapter, verse) {
    setNav("books");
    setHeader(false);
    const book = bookOf(n);
    main.replaceChildren();
    if (!book || !hasText(n)) {
      main.append(el("article", { class: "card" }, [
        el("h2", { text: book ? book.name : "Book" }),
        el("p", { text: "Text not yet available." })
      ]));
      return;
    }
    const data = await loadText(n);
    const section = data.parts[part];
    if (!section || !section.chapters[chapter - 1]) {
      main.append(el("article", { class: "card" }, [el("p", { text: "That chapter is not in this book." })]));
      return;
    }
    const verses = section.chapters[chapter - 1];
    remember({ n, part, chapter, verse: verse || null });
    const title = data.parts.length > 1 ? section.title : book.name;
    const card = el("article", { class: "card" });
    card.append(el("p", { class: "kicker", text: book.division + " · book " + book.n }));
    card.append(el("h2", { class: "chapter-title", text: title + " " + chapter }));
    card.append(el("p", { class: "muted", text: translationCredit(n) }));
    const about = el("details", { class: "about-text" });
    about.append(el("summary", { text: "About this text" }));
    about.append(el("p", { class: "muted", text: sourceLine(data) }));
    if (data.note) about.append(el("p", { class: "muted", text: data.note }));
    card.append(about);

    const bar = el("div", { class: "reader-bar" });
    bar.append(el("a", { class: "btn ghost", href: "#/book/" + n, text: "Chapters" }));
    card.append(bar);

    const box = el("div", { class: "verses" });
    let target = null;
    verses.forEach((line, i) => {
      const item = verseParts(line, i);
      const row = el("p", { class: "verse", id: "v-" + i });
      if (verse && fold(item.n) === fold(verse) && !target) {
        row.classList.add("on");
        target = row;
      }
      row.append(el("span", { class: "vn", text: item.n }), el("span", { text: item.t }));
      row.tabIndex = 0;
      row.onclick = () => pickVerse(card, box, { n, part, chapter, index: i, verse: item.n, text: item.t });
      box.append(row);
    });
    card.append(box);

    const prev = neighbor(n, part, chapter, -1);
    const next = neighbor(n, part, chapter, 1);
    const nav = el("div", { class: "chapter-nav" });
    nav.append(prev
      ? el("a", { class: "btn", href: "#/read/" + n + "/" + prev.part + "/" + prev.chapter, text: "Previous chapter" })
      : el("span"));
    nav.append(next
      ? el("a", { class: "btn", href: "#/read/" + n + "/" + next.part + "/" + next.chapter, text: "Next chapter" })
      : el("span"));
    card.append(nav);
    main.append(card);
    if (target) target.scrollIntoView({ block: "center" });
  }

  function pickVerse(card, box, item) {
    box.querySelectorAll(".verse").forEach(v => v.classList.remove("picked"));
    const row = document.getElementById("v-" + item.index);
    if (row) row.classList.add("picked");
    const old = card.querySelector(".verse-actions");
    if (old) old.remove();
    const label = refLabel(item.n, item.part, item.chapter, item.verse);
    const payload = label + "  " + item.text + "  " + translationCredit(item.n);
    const actions = el("div", { class: "verse-actions" });
    const mark = el("button", { type: "button", text: isBookmarked(item) ? "Remove bookmark" : "Bookmark" });
    mark.onclick = () => {
      if (isBookmarked(item)) {
        state.bookmarks = state.bookmarks.filter(b => bookmarkKey(b) !== bookmarkKey(item));
        toast("Bookmark removed");
      } else {
        state.bookmarks.unshift({ ...item, label, saved: Date.now() });
        toast("Bookmark saved");
      }
      saveJSON(STORE.bookmarks, state.bookmarks);
      mark.textContent = isBookmarked(item) ? "Remove bookmark" : "Bookmark";
    };
    const copy = el("button", { type: "button", text: "Copy" });
    copy.onclick = () => copyText(payload);
    const share = el("button", { type: "button", text: "Share" });
    share.onclick = () => shareVerse(label, item.text + "  " + translationCredit(item.n));
    actions.append(mark, copy, share);
    row.after(actions);
    remember({ n: item.n, part: item.part, chapter: item.chapter, verse: item.verse });
  }

  function renderSearch(prefill) {
    setNav("search");
    setHeader(false);
    main.replaceChildren();
    const card = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "All books with text" }),
      el("h2", { text: "Search" }),
      el("p", { class: "muted", text: "Search ignores capital letters and accent marks. You can also type a reference such as John 3:16 or Enoch 1:9." })
    ]);
    const input = el("input", { type: "search", id: "q", placeholder: "Azazel, mercy, John 3:16", value: prefill || "" });
    const note = el("p", { class: "muted", id: "search-note", role: "status" });
    const hits = el("div", { class: "hit-list", id: "hits" });
    const run = () => {
      const raw = input.value.trim();
      hits.replaceChildren();
      if (!raw) { note.textContent = "Type a word or a reference."; return; }
      if (!state.index.length) { note.textContent = "The texts are still loading."; return; }
      const found = searchAll(raw);
      note.textContent = found.length ? found.length + (found.length === 80 ? " or more matches" : " matches") : "No verse here uses those words.";
      found.forEach(hit => {
        const btn = el("button", { class: "hit", type: "button" });
        btn.append(
          el("strong", { text: refLabel(hit.n, hit.part, hit.chapter, hit.verse) }),
          el("small", { text: hit.text })
        );
        btn.onclick = () => go("#/read/" + hit.n + "/" + hit.part + "/" + hit.chapter + "/" + encodeURIComponent(hit.verse));
        hits.append(btn);
      });
    };
    input.addEventListener("keydown", e => { if (e.key === "Enter") run(); });
    const btn = el("button", { class: "btn", type: "button", text: "Search" });
    btn.onclick = run;
    card.append(el("label", { class: "stack" }, ["Find a verse", input]));
    card.append(el("div", { class: "row-actions" }, [btn]));
    card.append(note, hits);
    main.append(card);
    input.focus();
    if (prefill) run();
  }

  function renderSaved() {
    setNav("saved");
    setHeader(false);
    main.replaceChildren();
    const card = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "On this device" }),
      el("h2", { text: "Bookmarks" })
    ]);
    if (!state.bookmarks.length) {
      card.append(el("p", { class: "muted", text: "No bookmarks yet. Open a chapter, tap a verse, then tap Bookmark." }));
    } else {
      const list = el("div", { class: "hit-list" });
      state.bookmarks.forEach(item => {
        const btn = el("button", { class: "hit", type: "button" });
        btn.append(el("strong", { text: item.label }), el("small", { text: item.text }));
        btn.onclick = () => go("#/read/" + item.n + "/" + item.part + "/" + item.chapter + "/" + encodeURIComponent(item.verse));
        list.append(btn);
      });
      card.append(list);
    }
    main.append(card);
  }

  function renderMore() {
    setNav("more");
    setHeader(false);
    main.replaceChildren();
    const settings = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "Reading" }),
      el("h2", { text: "Settings" })
    ]);
    const themeRow = el("div", { class: "setting" }, [
      el("span", { text: "Theme" }),
      el("div", { class: "size-controls" }, [
        themeButton("light", "Light"),
        themeButton("dark", "Dark")
      ])
    ]);
    const sizeRow = el("div", { class: "setting" }, [
      el("span", { text: "Text size" }),
      el("div", { class: "size-controls" }, [
        sizeButton(-1, "Smaller"),
        sizeButton(1, "Larger")
      ])
    ]);
    settings.append(themeRow, sizeRow);
    main.append(settings);

    const about = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "About this edition" }),
      el("h2", { text: "Sources" }),
      el("p", { text: "68 of 81 books have text. The other 13 stay listed and are marked not yet available." }),
      el("p", { class: "muted", text: "67 texts are the King James Version, 1769, with the Apocrypha. 1 Enoch is R. H. Charles, 1913." }),
      el("p", { class: "muted", text: "Each book page shows that book's translation and source. This app is an independent English edition. It is not a church edition." }),
      el("div", { class: "row-actions" }, [
        el("a", { class: "btn", href: "#/origin", text: "About and origin" }),
        el("a", { class: "btn ghost", href: "#/credits", text: "Credits and sources" })
      ])
    ]);
    main.append(about);

    const privacy = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "Privacy" }),
      el("h2", { text: "What this app keeps" }),
      el("p", { class: "muted", text: "No account and no ads. Page opens are counted by category only. Bookmarks and settings stay on this device." }),
      el("div", { class: "row-actions" }, [
        el("a", { class: "btn", href: "privacy.html", text: "Read the privacy page" })
      ])
    ]);
    main.append(privacy);
  }

  function themeButton(value, label) {
    const btn = el("button", { class: "btn" + (state.settings.theme === value ? "" : " ghost"), type: "button", text: label });
    btn.onclick = () => {
      state.settings.theme = value;
      saveJSON(STORE.settings, state.settings);
      applySettings();
      renderMore();
    };
    return btn;
  }
  function sizeButton(delta, label) {
    const btn = el("button", { class: "btn ghost", type: "button", text: label });
    btn.onclick = () => {
      state.settings.size = (Number(state.settings.size) || 18) + delta;
      saveJSON(STORE.settings, state.settings);
      applySettings();
    };
    return btn;
  }

  function cite(text, href) {
    const p = el("p", { class: "cite" });
    p.append(document.createTextNode(text + " "));
    if (href) {
      const a = el("a", { href, text: href });
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      p.append(a);
    }
    return p;
  }

  function renderOrigin() {
    setNav("home");
    setHeader(false);
    main.replaceChildren();
    const card = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "About and origin" }),
      el("h2", { text: "The church and this edition" }),
      el("p", { text: "This is the 81-book canon of the Ethiopian Orthodox Tewahedo Church: 46 Old Testament books and 35 New Testament books. 81 Canon is an independent English edition. It is not affiliated with, published by, or endorsed by the Ethiopian Orthodox Tewahedo Church." }),
      el("h3", { class: "chapter-title", text: "Historical record" }),
      el("p", { text: "The church took root in the kingdom of Aksum in the fourth century. King Ezana was baptized, and Christianity became the religion of the kingdom. Frumentius, later called Abba Salama, was consecrated the first bishop by Athanasius of Alexandria." }),
      el("p", { text: "The Bible was translated into Ge'ez, the classical language of the church. The church's own account places the major translation of the Scriptures into Ge'ez in the Aksumite period and associates a large share of that work with the Nine Saints. Britannica likewise says that toward the end of the fifth century, monks from Syria encouraged the translation of the Scriptures into Ge'ez." }),
      el("p", { text: "The church preserved books that later became rare or lost in other languages. Its published account says the complete Book of Enoch and the Book of Jubilees, also called Kufale, were kept in the Ethiopic version. Scholars still rely on that Ge'ez witness for those books." }),
      el("h3", { class: "chapter-title", text: "Church tradition" }),
      el("p", { text: "Church tradition also honors the Ethiopian official in Acts 8, baptized by Philip, as an early link between the gospel and Ethiopia. That link is church tradition. The well documented founding of the church as a kingdom faith belongs to the fourth century at Aksum." }),
      el("h3", { class: "chapter-title", text: "What you are reading" }),
      el("p", { text: "67 books in this edition are the King James Version, first published in 1611 and printed here in the 1769 text, with the Apocrypha. Those books were translated from Hebrew, Aramaic, and Greek, not from Ge'ez. The Apocrypha in that edition were translated from Greek and Latin." }),
      el("p", { text: "Henok (1 Enoch) is R. H. Charles's 1913 translation from the Ethiopic. 13 books have no text yet. They stay listed and are marked not yet available." }),
      el("p", { text: "Scholars distinguish a narrower and a broader Ethiopian canon. R. W. Cowley described both in 1974. This edition follows the broader 81-book list published by the church: 46 Old Testament books and 35 New Testament books." }),
      el("p", { text: "Where the church's published English name differs, that name is shown beside the book. Known differences in content or order are noted on the book page. Examples include the Prayer of Manasseh, 4 Baruch, the placement of Sirach, and Meqabyan, which is not the Greek books of Maccabees." }),
      el("h3", { class: "chapter-title", text: "Sources for this page" }),
      cite("Ethiopian Orthodox Tewahedo Church, The Bible, citing A Short History, Faith and Order of the Ethiopian Orthodox Tewahido Church, Holy Synod, Addis Ababa, 1983.", "https://ethiopianorthodox.org/english/canonical/books.html"),
      cite("Ethiopian Orthodox Tewahedo Church, The Role of the Ethiopian Orthodox Church in Literature and Art.", "https://www.ethiopianorthodox.org/english/ethiopian/literature.html"),
      cite("Encyclopaedia Britannica, Ethiopian Orthodox Tewahedo Church.", "https://www.britannica.com/topic/Ethiopian-Orthodox-Tewahedo-Church"),
      cite("R. W. Cowley, The Biblical Canon of the Ethiopian Orthodox Church Today, Ostkirchliche Studien 23 (1974): 318-323."),
      cite("Bruk A. Asale, The Ethiopian Orthodox Tewahedo Church Canon of the Scriptures: Neither Open nor Closed, The Bible Translator 67.2 (2016): 202-222.", "https://doi.org/10.1177/2051677016651486"),
      el("div", { class: "row-actions" }, [
        el("a", { class: "btn", href: "#/", text: "Back home" }),
        el("a", { class: "btn ghost", href: "#/credits", text: "Credits and sources" })
      ])
    ]);
    main.append(card);
  }

  function renderCredits() {
    setNav("more");
    setHeader(false);
    main.replaceChildren();
    const card = el("article", { class: "card" }, [
      el("p", { class: "kicker", text: "Credits and sources" }),
      el("h2", { text: "Translations, texts, and rights" }),
      el("p", { text: "This app does not claim copyright over the scripture texts. The credits below name each translation, its source, and its rights status." }),
      el("h3", { class: "chapter-title", text: "King James Version" }),
      el("p", { text: "67 books: The Holy Bible, King James Version, first published in 1611, in the 1769 text, with the Apocrypha. The Old Testament was translated from Hebrew and Aramaic. The New Testament was translated from Greek. The Apocrypha were translated from Greek and Latin." }),
      el("p", { text: "Rights: outside the United Kingdom, the 1769 King James text is generally treated as public domain. In the United Kingdom, rights in the Authorized Version are vested in the Crown and administered by Cambridge University Press, the Crown's patentee. Cambridge permits limited quotation under its published rules." }),
      cite("Cambridge University Press, Bibles rights and permissions.", "https://www.cambridge.org/mt/universitypress/bibles/about/rights-and-permissions"),
      el("h3", { class: "chapter-title", text: "1 Enoch" }),
      el("p", { text: "R. H. Charles, The Book of Enoch (1 Enoch), in The Apocrypha and Pseudepigrapha of the Old Testament in English, Volume II, Oxford: Clarendon Press, 1913. Charles translated from the Ethiopic. He died in 1931. The 1913 translation is treated as public domain." }),
      el("p", { text: "The English text follows the Wikisource transcription of The Book of Enoch (Charles)." }),
      cite("Wikisource, The Book of Enoch (Charles).", "https://en.wikisource.org/wiki/The_Book_of_Enoch_(Charles)"),
      el("p", { text: "Verse numbers follow Charles, including lettered verses and a few verses printed out of numerical order. Chapters 91 to 93 keep his chapter numbers. In those chapters the Apocalypse of Weeks is rearranged. Chapter 90 includes both sets of verses 13 to 18." }),
      el("h3", { class: "chapter-title", text: "Book list and history" }),
      el("p", { text: "The 81-book list and the church's published English names follow the Ethiopian Orthodox Tewahedo Church page The Bible. Notes on the narrower and broader canon follow R. W. Cowley, 1974. Historical notes follow Britannica, the church literature page, and Bruk A. Asale, 2016." }),
      cite("Church book list.", "https://ethiopianorthodox.org/english/canonical/books.html"),
      cite("R. W. Cowley, The Biblical Canon of the Ethiopian Orthodox Church Today, Ostkirchliche Studien 23 (1974): 318-323."),
      el("h3", { class: "chapter-title", text: "App assets" }),
      el("p", { text: "The app uses the fonts already on your device. The icons are original drawings of an open book on navy. No outside JavaScript library is included." }),
      el("p", { text: "Publisher of this independent edition: SWAGG Consulting LLC, Grand Junction, CO." }),
      el("div", { class: "row-actions" }, [
        el("a", { class: "btn", href: "#/origin", text: "About and origin" }),
        el("a", { class: "btn ghost", href: "#/", text: "Back home" })
      ])
    ]);
    main.append(card);
  }

  async function render() {
    const { parts } = route();
    try {
      if (!parts.length) renderHome();
      else if (parts[0] === "books") renderBooks();
      else if (parts[0] === "book") await renderBook(Number(parts[1]));
      else if (parts[0] === "read") await renderRead(Number(parts[1]), Number(parts[2] || 0), Number(parts[3] || 1), parts[4] ? decodeURIComponent(parts[4]) : null);
      else if (parts[0] === "search") renderSearch(parts[1] ? decodeURIComponent(parts[1]) : "");
      else if (parts[0] === "saved") renderSaved();
      else if (parts[0] === "more") renderMore();
      else if (parts[0] === "origin") renderOrigin();
      else if (parts[0] === "credits") renderCredits();
      else renderHome();
    } catch (err) {
      main.replaceChildren(el("article", { class: "card" }, [
        el("h2", { text: "This page could not open" }),
        el("p", { class: "muted", text: "If you are offline, wait until the app says it is ready offline, then try again." })
      ]));
    }
    main.focus({ preventScroll: true });
  }

  async function checkOfflineReady() {
    if (!("caches" in window)) {
      statusEl.textContent = "Offline copy unavailable";
      return;
    }
    try {
      const cache = await caches.open("canon81-app-v2");
      const books = await cache.match("data/books.json") || await cache.match(new URL("data/books.json", location.href).href);
      let missing = 0;
      for (const n of state.has) {
        const hit = await cache.match("data/texts/" + n + ".json") || await cache.match(new URL("data/texts/" + n + ".json", location.href).href);
        if (!hit) missing += 1;
      }
      state.offlineReady = Boolean(books) && missing === 0;
      statusEl.textContent = state.offlineReady ? "Ready offline" : "Saving for offline";
      statusEl.classList.toggle("ready", state.offlineReady);
      statusEl.classList.toggle("wait", !state.offlineReady);
    } catch {
      statusEl.textContent = "Saving for offline";
    }
  }

  async function registerWorker() {
    if (!("serviceWorker" in navigator)) {
      statusEl.textContent = "Offline copy unavailable";
      return;
    }
    try {
      await navigator.serviceWorker.register("sw.js", { scope: "./" });
      await navigator.serviceWorker.ready;
      await checkOfflineReady();
      if (!state.offlineReady) {
        setTimeout(checkOfflineReady, 1200);
        setTimeout(checkOfflineReady, 3000);
      }
    } catch {
      statusEl.textContent = "Offline copy unavailable";
    }
  }

  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    state.deferredInstall = event;
    const btn = document.getElementById("install-btn");
    if (btn) btn.hidden = false;
  });
  window.addEventListener("hashchange", render);
  window.addEventListener("online", checkOfflineReady);

  async function start() {
    state.settings = Object.assign({ theme: "light", size: 18 }, loadJSON(STORE.settings, {}));
    state.place = loadJSON(STORE.place, null);
    state.bookmarks = loadJSON(STORE.bookmarks, []);
    applySettings();
    const catalog = await fetchJSON("data/books.json");
    state.books = catalog.books;
    state.divisions = catalog.divisions;
    state.has = new Set(catalog.has);
    await loadAllTexts();
    await render();
    registerWorker();
  }

  start().catch(() => {
    main.replaceChildren(el("article", { class: "card" }, [
      el("h2", { text: "The books could not load" }),
      el("p", { class: "muted", text: "Connect once so the app can save the texts on this device." })
    ]));
  });
})();
