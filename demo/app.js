import { LIVE } from "./tools.js";

const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
};
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

// ---------- try a message ----------
const EXAMPLES = [
  ["Chat", "bhai mera aadhaar 9724 7417 7745 hai aur upi priya.nair@okaxis\ncall karna 98200 45671 pe"],
  ["KYC email", "Hello, I am Swati Pillai. My PAN is JQBPC7888B and account 29921099594373, IFSC HDFC0004512.\nWrite to swati.pillai@gmail.com"],
  ["Order update", "Invoice No. 9240679552 dated 12/03/2026, amount ₹1,43,987.00\nYour ticket is 4370-4916-1301"],
  ["Scanned card", "GOVERNMENT OF INDIA\nAnjali Pandey\n4158 Z6l4 2860"],
];

function masked(text, spans) {
  const out = el("p", "out");
  let at = 0;
  const merged = [];
  for (const s of [...spans].sort((a, b) => a[0] - b[0] || b[1] - a[1])) {
    const last = merged.at(-1);
    if (last && s[0] < last[1]) last[1] = Math.max(last[1], s[1]);
    else merged.push([...s]);
  }
  for (const [s, e, label] of merged) {
    out.append(text.slice(at, s), el("mark", "tag", label.toLowerCase().replace(/^in_/, "").replaceAll("_", " ")));
    at = e;
  }
  out.append(text.slice(at));
  return [out, merged.length];
}

function row(name, reading, body) {
  const r = el("article", "row"), h = el("header");
  h.append(el("h3", "", name), el("span", "measured", reading));
  r.append(h, body);
  return r;
}

function drawLive() {
  const text = $("msg").value;
  $("clear").disabled = !text;
  if (!text.trim()) {
    $("live").replaceChildren(el("p", "empty", "Paste a message, or pick an example, to see what each tool hides."));
    return;
  }
  $("live").replaceChildren(...LIVE.map(({ name, run }) => {
    try {
      const [out, n] = masked(text, run(text));
      return row(name, n ? `${n} hidden` : "nothing hidden", out);
    } catch {
      return row(name, "stopped", el("p", "out", "The result for this message could not be shown."));
    }
  }));
}

for (const [name, text] of EXAMPLES) {
  const b = el("button", "btn", name);
  b.type = "button";
  b.onclick = () => { $("msg").value = text; drawLive(); };
  $("examples").append(b);
}
let timer;
$("msg").addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(drawLive, 120); });
$("clear").onclick = () => { $("msg").value = ""; drawLive(); $("msg").focus(); };
$("msg").value = EXAMPLES[0][1];
drawLive();

// ---------- browse saved results ----------
const CATS = {
  clean_en: "English forms and emails", hinglish_chat: "Hinglish chat", indic_script: "Indian languages", devanagari_digits: "Hindi digits",
  ocr_noise: "Scanning errors", split_format: "Split numbers", checksum_fail_negative: "Fake ID look-alikes", near_miss_negative: "Order and bill numbers",
  upi_handles: "UPI IDs", ifsc_bank: "Bank details", mixed_paragraph: "Many types at once", llm_prompt: "AI prompts",
  names_addresses: "Names and addresses", name_lookalike_negative: "Shop and place names",
};
const LANGS = { en: "English", hinglish: "Hinglish", hi: "Hindi", mr: "Marathi", ta: "Tamil", bn: "Bengali", te: "Telugu", gu: "Gujarati", kn: "Kannada", ml: "Malayalam", pa: "Punjabi", or: "Odia" };
let data, list = [], at = 0;

function paint(text, kinds) {
  const out = el("p", "out");
  for (let i = 0; i < text.length;) {
    let j = i;
    while (j < text.length && kinds[j] === kinds[i]) j++;
    out.append(kinds[i] ? el("mark", kinds[i], text.slice(i, j)) : text.slice(i, j));
    i = j;
  }
  return out;
}

function compare(c, preds) {
  const on = new Uint8Array(c.text.length), kinds = Array(c.text.length).fill("");
  for (const [s, e] of preds) for (let i = s; i < e; i++) { on[i] = 1; kinds[i] = "extra"; }
  let hidden = 0, wrong = 0;
  for (const [s, e] of c.gold) {
    let all = true;
    for (let i = s; i < e; i++) {
      const counts = /[\p{L}\p{M}\p{N}]/u.test(c.text[i]); // spaces and signs take the colour of their neighbour
      kinds[i] = on[i] ? "hid" : counts ? "miss" : i > s ? kinds[i - 1] : on[i + 1] ? "hid" : "miss";
      all &&= on[i] === 1 || !counts;
    }
    hidden += all;
  }
  for (const [s, e, badGstin] of c.decoys) {
    // As in the scores: a PAN found inside a bad GSTIN is not a mistake.
    const hits = preds.filter(([a, b, label]) => a < e && s < b && !(badGstin && label === "PAN"));
    const any = hits.length > 0;
    for (const [a, b] of hits) for (let i = Math.max(a, s); i < Math.min(b, e); i++) kinds[i] = "wrong";
    wrong += any;
  }
  return { out: paint(c.text, kinds), hidden, wrong };
}

function drawSaved() {
  const box = $("saved");
  $("prev").disabled = $("next").disabled = list.length < 2;
  $("count").textContent = list.length ? `${at + 1} of ${list.length}` : "0 of 0";
  if (!list.length) {
    const b = el("button", "btn", "Show all messages");
    b.type = "button";
    b.onclick = () => { $("cat").value = $("lang").value = ""; filter(); };
    const p = el("div", "empty");
    p.append(el("p", "", "No messages of this kind in this language."), b);
    box.replaceChildren(p);
    return;
  }
  const c = list[at], src = el("div", "source"), key = el("ul", "key"), grid = el("div", "grid");
  src.append(el("p", "out", c.text));
  for (const [k, t] of [["hid", "hidden"], ["miss", "personal data left visible"], ["wrong", "harmless, hidden by mistake"], ["extra", "other text hidden"]]) {
    const li = el("li");
    li.append(el("mark", k, t));
    key.append(li);
  }
  src.append(key);
  data.tools.forEach((t, i) => {
    const r = compare(c, c.preds[i]), bits = [];
    if (c.gold.length) bits.push(`${r.hidden} of ${c.gold.length} hidden`);
    if (c.decoys.length) bits.push(r.wrong ? plural(r.wrong, "mistake") : "no mistakes");
    grid.append(row(t.name, bits.join(", ") || "nothing to hide", r.out));
  });
  box.replaceChildren(src, grid);
}

function save() {
  const q = new URLSearchParams();
  if ($("cat").value) q.set("kind", $("cat").value);
  if ($("lang").value) q.set("lang", $("lang").value);
  if (at) q.set("n", at + 1);
  history.replaceState(null, "", "#browse" + (q.size ? "?" + q : ""));
}
function filter(start = 0) {
  list = data.cases.filter((c) => (!$("cat").value || c.cat === $("cat").value) && (!$("lang").value || c.lang === $("lang").value));
  at = Math.min(Math.max(0, start), Math.max(0, list.length - 1));
  drawSaved();
  save();
}
const step = (d) => { at = (at + d + list.length) % list.length; drawSaved(); save(); };
$("prev").onclick = () => step(-1);
$("next").onclick = () => step(1);
$("cat").onchange = $("lang").onchange = () => filter();

const options = (sel, first, map) => sel.replaceChildren(new Option(first, ""), ...Object.entries(map).map(([v, t]) => new Option(t, v)));
options($("cat"), "All kinds", CATS);
options($("lang"), "All languages", LANGS);

async function openBrowse(q) {
  if (!data) {
    $("prev").disabled = $("next").disabled = true;
    $("saved").replaceChildren(...[1, 2, 3].map(() => el("div", "wait")));
    try {
      const r = await fetch("data.json");
      if (!r.ok) throw new Error(r.status);
      data = await r.json();
    } catch {
      const p = el("div", "empty"), b = el("button", "btn", "Try again");
      b.type = "button";
      b.onclick = () => openBrowse(q);
      p.append(el("p", "", "The saved results did not load. Check your connection."), b);
      $("saved").replaceChildren(p);
      return;
    }
  }
  $("cat").value = q.get("kind") in CATS ? q.get("kind") : "";
  $("lang").value = q.get("lang") in LANGS ? q.get("lang") : "";
  filter((parseInt(q.get("n"), 10) || 1) - 1);
}

// ---------- tabs ----------
const tabs = [$("tab-try"), $("tab-browse")];
function show(name, q = new URLSearchParams()) {
  for (const t of tabs) {
    const on = t.id === "tab-" + name;
    t.setAttribute("aria-selected", on);
    t.tabIndex = on ? 0 : -1;
    $(t.getAttribute("aria-controls")).hidden = !on;
  }
  if (name === "browse") openBrowse(q);
}
for (const t of tabs) {
  t.onclick = () => { location.hash = t.getAttribute("aria-controls"); };
  t.onkeydown = (e) => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    const o = tabs[1 - tabs.indexOf(t)];
    o.focus();
    o.click();
  };
}
function route() {
  const [name, q] = location.hash.slice(1).split("?");
  show(name === "browse" ? "browse" : "try", new URLSearchParams(q));
}
addEventListener("hashchange", route);
route();
