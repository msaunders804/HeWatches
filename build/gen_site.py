"""Generate the static website (site/) from the docs. No server code: host the folder as is.

    python build/gen_site.py

Writes:
  site/index.html             Meridian Institute Offsite Records: the password page
  site/r/<hash>.html          the records behind the password (docs/04, "Website" section), with the
                              Ribcage drawn block by block from docs/01. Its name is the SHA-256 of the
                              password, so the password never appears in the site's source.
  site/hints.html             the hint guide (docs/07), not linked from anywhere. Optional to host.
  site/assets/                style.css, sha256.js, login.js
  site/robots.txt             keep it all out of search engines

Hosting notes: turn directory listing OFF (or the records page can be found by browsing r/).
Any static host works (plain HTTP too: the login does not need the browser's crypto API).
"""

import hashlib
import html
import re
import shutil

import hwconfig
from arena import ribcage

REPO = hwconfig.REPO
OUT = REPO / "site"
CFG = hwconfig.load()
PASSWORD = "STILLWATER"   # the cipher answer (docs/04, X-03); the site only stores its hash
HASH = hashlib.sha256(PASSWORD.encode()).hexdigest()[:32]


def inline(text: str) -> str:
    """Escape, then **bold** -> unredacted highlight, *italic*, `code`."""
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r'<mark class="unred">\1</mark>', t)
    t = re.sub(r"(?<!\*)\*(?!\s)(.+?)\*", r"<em>\1</em>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


def website_docs() -> list[dict]:
    text = (REPO / "docs" / "04-act2-text.md").read_text(encoding="utf-8")
    sec = text[text.index("## Website: Meridian Institute Offsite Records"):]
    docs = []
    for m in re.finditer(r"### (Document \d+: .+?)\n(.*?)(?=\n### |\Z)", sec, re.S):
        paras = [p.strip() for p in m.group(2).strip().split("\n\n") if p.strip()]
        # Italic-only paragraphs and design notes are notes to the writer, not page text.
        paras = [p for p in paras if not (p.startswith("*") and not p.startswith("**"))]
        docs.append({"title": m.group(1), "paras": paras})
    return docs


LEGEND = {"O": ("crying", "Crying obsidian"), "E": ("echo", "Crying obsidian with an echo shard in an item frame"),
          "K": ("catalyst", "Sculk catalyst"), "U": ("copper", "Waxed copper"), ".": ("open", "Open")}


def ribcage_html() -> str:
    rows = ribcage()
    cells = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            cls, name = LEGEND[ch]
            cells.append(f'<div class="cell {cls}" title="{name} (row {r + 1}, column {c + 1})">'
                         f'<span>{"" if ch == "." else ch}</span></div>')
    counts = {k: sum(row.count(k) for row in rows) for k in "OEKU"}
    legend = "".join(f'<li><span class="swatch {LEGEND[k][0]}">{k}</span>{LEGEND[k][1]}</li>' for k in "OEKU") + \
        f'<li><span class="swatch open"></span>{LEGEND["."][1]}</li>'
    ascii_rows = "\n".join(" ".join(row) for row in rows)
    return f"""
<figure class="ribcage">
  <figcaption>Fig. C-1. Release Aperture frame, front view, top row first. 7 wide by 13 tall.</figcaption>
  <div class="grid">{''.join(cells)}</div>
  <ul class="legend">{legend}</ul>
  <p class="tally">Totals: {counts['O'] + counts['E']} crying obsidian ({counts['E']} of them hold an echo shard in an item frame),
  {counts['K']} sculk catalysts, {counts['U']} waxed copper.</p>
  <pre class="ascii" aria-label="The same pattern as text">{ascii_rows}

O crying obsidian   E crying obsidian + echo shard in an item frame
K sculk catalyst    U waxed copper   . open</pre>
</figure>"""


def page(title: str, body: str, extra_head: str = "", cls: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{'../' if cls == 'records' else ''}assets/style.css">
{extra_head}
</head>
<body class="{cls}">
{body}
</body>
</html>
"""


HEADER = """<header class="masthead">
  <div class="seal" aria-hidden="true">M</div>
  <div>
    <div class="org">MERIDIAN INSTITUTE</div>
    <div class="sub">Offsite Records Service &middot; Remediation Division</div>
  </div>
</header>"""


def index_html() -> str:
    body = f"""{HEADER}
<main class="terminal">
  <div class="panel">
    <p class="status">RECORDS TERMINAL &middot; <span class="blink">LOCKED</span></p>
    <p>Restricted archive. Authorized personnel only.<br>Password set by: E. Marrow</p>
    <form id="login" autocomplete="off">
      <label for="pw">ARCHIVE PASSWORD</label>
      <input id="pw" name="pw" type="password" spellcheck="false" autocapitalize="characters" autofocus>
      <button type="submit">ACCESS</button>
    </form>
    <p id="msg" class="msg" role="status" aria-live="polite"></p>
  </div>
  <p class="foot">Session logged. Unauthorized access is a violation of Institute policy.</p>
</main>
<script src="assets/sha256.js"></script>
<script src="assets/login.js"></script>"""
    return page("Meridian Institute: Offsite Records", body)


def records_html() -> str:
    docs = website_docs()
    sections = []
    for i, d in enumerate(docs, 1):
        parts = []
        for p in d["paras"]:
            parts.append(f"<p>{inline(p)}</p>")
            if p.startswith("Frame pattern:"):
                parts.append(ribcage_html())
        sections.append(f"""<article class="doc">
  <div class="doc-head"><span class="docno">DOC {i:02d}</span><h2>{html.escape(d['title'].split(': ', 1)[1])}</h2>
  <span class="stamp">UNREDACTED</span></div>
  {''.join(parts)}
</article>""")
    body = f"""{HEADER}
<nav class="bar"><span>ACCESS GRANTED &middot; CLEARANCE: E. MARROW</span>
<button onclick="window.print()" class="print">PRINT</button></nav>
<main class="records">
<p class="note">Highlighted text was redacted in the onsite copies.</p>
{''.join(sections)}
<p class="foot">END OF RECORDS</p>
</main>"""
    return page("Meridian Institute: Records R-1", body, cls="records")


def hints_html() -> str:
    text = (REPO / "docs" / "07-hint-guide.md").read_text(encoding="utf-8")
    lab = " ".join(str(v) for v in CFG["locations"]["lab"]["lore_coords"])
    camp = " ".join(str(v) for v in CFG["locations"]["camp"]["lore_coords"])
    domain = CFG["placeholders"]["DOMAIN"]
    text = text.replace("{LAB}", lab).replace("{CAMP}", camp).replace("{DOMAIN}", domain)
    text = text[:text.index("## For the host")]
    out, n = [], 0
    for block in re.split(r"\n(?=## )", text)[1:]:                  # [0] is the preamble
        head, _, rest = block.partition("\n")
        out.append(f"<section><h2>{inline(head[3:])}</h2>")
        for q in re.finditer(r"### (.+?)\n(.*?)(?=\n### |\Z)", rest, re.S):
            tiers = re.findall(r"- \*\*(Nudge|Hint|Answer):\*\* (.+)", q.group(2))
            n += 1
            items = "".join(
                f'<details class="tier {t.lower()}"><summary>{t}</summary><p>{inline(v)}</p></details>'
                for t, v in tiers)
            out.append(f'<div class="q"><h3>{inline(q.group(1))}</h3>{items}</div>')
        out.append("</section>")
    body = f"""<header class="masthead plain"><div><div class="org">HE WATCHES</div>
<div class="sub">Hint guide &middot; open only as far as you need</div></div></header>
<main class="hints">
<p class="note">Each question has three steps: a nudge, a hint, and the answer. Tap one at a time.</p>
{''.join(out)}
</main>"""
    return page("He Watches: hints", body, cls="hintpage")


CSS = r"""
:root { --ink:#1d2421; --paper:#e9e6dc; --rule:#b9b3a3; --dim:#6b6a61; --term:#0e1311; --glow:#9fd6b4;
  --hi:#f4e27a; --crying:#2a0f45; --crying2:#7b2fd1; --cat:#0b3e46; --cat2:#2fd9d0; --cu:#b8693f; --cu2:#e39a6a; }
* { box-sizing:border-box; }
body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.55 "Courier New", Courier, monospace; }
.masthead { display:flex; gap:14px; align-items:center; padding:18px 22px; border-bottom:3px double var(--ink);
  background:#dcd8cb; }
.seal { width:46px; height:46px; border:3px solid var(--ink); border-radius:50%; display:grid; place-items:center;
  font:bold 24px Georgia, serif; }
.org { font:bold 20px Georgia, serif; letter-spacing:.18em; }
.sub { font-size:13px; color:var(--dim); letter-spacing:.06em; }
.terminal { max-width:560px; margin:8vh auto; padding:0 16px; }
.panel { background:var(--term); color:var(--glow); padding:26px; border:1px solid #2c3a33;
  box-shadow:0 0 0 6px #c9c4b4, 0 10px 30px rgba(0,0,0,.35); }
.panel p { margin:0 0 14px; }
.status { letter-spacing:.12em; }
.blink { animation:blink 1.1s steps(2) infinite; }
@keyframes blink { 50% { opacity:0; } }
label { display:block; font-size:12px; letter-spacing:.2em; margin:18px 0 6px; }
input { width:100%; background:#060908; color:var(--glow); border:1px solid #3c5247; padding:10px; font:18px monospace;
  letter-spacing:.25em; text-transform:uppercase; }
input:focus { outline:1px solid var(--glow); }
button { margin-top:14px; background:transparent; color:var(--glow); border:1px solid var(--glow); padding:8px 18px;
  font:14px monospace; letter-spacing:.2em; cursor:pointer; }
button:hover { background:#173024; }
.msg { min-height:1.5em; margin-top:16px !important; color:#e88; letter-spacing:.1em; }
.foot { text-align:center; color:var(--dim); font-size:12px; margin:24px 0; letter-spacing:.08em; }
.bar { display:flex; justify-content:space-between; align-items:center; padding:8px 22px; background:var(--ink);
  color:var(--paper); font-size:13px; letter-spacing:.12em; }
.bar .print { margin:0; color:var(--paper); border-color:var(--paper); padding:4px 12px; font-size:12px; }
.records, .hints { max-width:760px; margin:0 auto; padding:20px 18px 40px; }
.note { color:var(--dim); font-size:14px; border-left:3px solid var(--rule); padding-left:10px; }
.doc { background:#f6f4ee; border:1px solid var(--rule); padding:22px 24px; margin:22px 0;
  box-shadow:2px 3px 0 var(--rule); }
.doc-head { display:flex; flex-wrap:wrap; gap:10px; align-items:baseline; border-bottom:1px solid var(--rule);
  margin-bottom:14px; padding-bottom:8px; }
.doc h2 { font:bold 19px Georgia, serif; margin:0; flex:1; }
.docno { font-size:12px; color:var(--dim); letter-spacing:.15em; }
.stamp { color:#8b1d1d; border:2px solid #8b1d1d; padding:1px 8px; font-size:12px; letter-spacing:.2em;
  transform:rotate(-4deg); }
mark.unred { background:var(--hi); color:inherit; padding:0 3px; }
.ribcage { margin:22px 0; padding:18px; border:1px dashed var(--rule); background:#fbfaf6; }
.ribcage figcaption { font-size:13px; color:var(--dim); margin-bottom:14px; }
.grid { display:grid; grid-template-columns:repeat(7, 42px); grid-auto-rows:42px; gap:3px; justify-content:center;
  margin:0 auto 16px; }
.cell { display:grid; place-items:center; font:bold 14px monospace; border-radius:2px; }
.cell.open { background:repeating-linear-gradient(45deg, #efece4 0 4px, #e6e2d7 4px 8px); }
.cell.crying, .swatch.crying { background:radial-gradient(circle at 30% 35%, var(--crying2) 0 3px, transparent 4px),
  radial-gradient(circle at 70% 70%, var(--crying2) 0 2px, transparent 3px), var(--crying); color:#cfb4ff; }
.cell.echo, .swatch.echo { background:radial-gradient(circle at 50% 50%, #9ff 0 6px, #144 7px, transparent 9px),
  var(--crying); color:#e0ffff; outline:3px solid #8a6b3f; outline-offset:-3px; }
.cell.catalyst, .swatch.catalyst { background:radial-gradient(circle at 50% 50%, var(--cat2) 0 5px, transparent 7px),
  linear-gradient(#1a1f22, #1a1f22) top/100% 35% no-repeat, var(--cat); color:#bff; }
.cell.copper, .swatch.copper { background:linear-gradient(135deg, var(--cu2), var(--cu)); color:#3b1c0c; }
.legend { list-style:none; padding:0; margin:0 auto; max-width:520px; font-size:14px; }
.legend li { display:flex; align-items:center; gap:10px; margin:6px 0; }
.swatch { width:24px; height:24px; display:inline-grid; place-items:center; font:bold 11px monospace; flex:none;
  border:1px solid var(--rule); }
.swatch.open { background:repeating-linear-gradient(45deg, #efece4 0 4px, #e6e2d7 4px 8px); }
.tally { font-size:14px; text-align:center; }
.ascii { display:none; }
.hintpage { background:#16191a; color:#d8d6cf; }
.hintpage .masthead { background:#0f1112; border-color:#444; }
.hintpage .sub, .hintpage .note { color:#8d8b84; }
.hints section { margin:28px 0; }
.hints h2 { font:bold 20px Georgia, serif; border-bottom:1px solid #444; padding-bottom:6px; }
.hints h3 { font-size:16px; margin:18px 0 8px; color:#fff; }
.tier { margin:4px 0 4px 10px; border-left:3px solid #444; padding:2px 10px; }
.tier summary { cursor:pointer; color:#9ab; letter-spacing:.08em; }
.tier.hint summary { color:#cb9; }
.tier.answer summary { color:#e99; }
.tier p { margin:6px 0 10px; }
.hints code { background:#222; padding:0 4px; }
@media (max-width:420px) { .grid { grid-template-columns:repeat(7, 34px); grid-auto-rows:34px; } }
@media print {
  body { background:#fff; font-size:12pt; }
  .bar, .note { display:none; }
  .doc { box-shadow:none; break-inside:avoid; }
  .ribcage { break-inside:avoid; }
  .cell, .swatch, mark.unred { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
  .ascii { display:block; font-size:11pt; margin-top:14px; }
}
"""

SHA256_JS = r"""/* Small SHA-256 (public domain style implementation) so the login works over plain HTTP too. */
function sha256Hex(ascii) {
  function rr(v, n) { return (v >>> n) | (v << (32 - n)); }
  var K = [], H = [], primes = [], isComp = {}, n, i, j;
  for (n = 2; primes.length < 64; n++) {
    if (!isComp[n]) { for (i = n * n; i < 400; i += n) isComp[i] = 1; primes.push(n); }
  }
  for (i = 0; i < 64; i++) {
    if (i < 8) H[i] = (Math.pow(primes[i], 1 / 2) * 4294967296) | 0;
    K[i] = (Math.pow(primes[i], 1 / 3) * 4294967296) | 0;
  }
  var bytes = unescape(encodeURIComponent(ascii)), words = [], len = bytes.length * 8;
  bytes += "\x80";
  while (bytes.length % 64 - 56) bytes += "\x00";
  for (i = 0; i < bytes.length; i++) words[i >> 2] |= bytes.charCodeAt(i) << ((3 - i) % 4) * 8;
  words[words.length] = (len / 4294967296) | 0;
  words[words.length] = len | 0;
  for (j = 0; j < words.length; j += 16) {
    var w = words.slice(j, j + 16), h = H.slice(0, 8);
    for (i = 0; i < 64; i++) {
      if (i >= 16) {
        var a = w[i - 15], b = w[i - 2];
        w[i] = (w[i - 16] + (rr(a, 7) ^ rr(a, 18) ^ (a >>> 3)) + w[i - 7] + (rr(b, 17) ^ rr(b, 19) ^ (b >>> 10))) | 0;
      }
      var e = h[4], t1 = h[7] + (rr(e, 6) ^ rr(e, 11) ^ rr(e, 25)) + ((e & h[5]) ^ (~e & h[6])) + K[i] + w[i];
      var s = h[0], t2 = (rr(s, 2) ^ rr(s, 13) ^ rr(s, 22)) + ((s & h[1]) ^ (s & h[2]) ^ (h[1] & h[2]));
      h = [(t1 + t2) | 0].concat(h);
      h[4] = (h[4] + t1) | 0;
      h.length = 8;
    }
    for (i = 0; i < 8; i++) H[i] = (H[i] + h[i]) | 0;
  }
  var hex = "";
  for (i = 0; i < 8; i++) for (j = 3; j >= 0; j--) { var bb = (H[i] >> (j * 8)) & 255; hex += (bb < 16 ? "0" : "") + bb.toString(16); }
  return hex;
}
"""

LOGIN_JS = r"""/* The records page is named after the password's SHA-256, so the password is never in this source. */
(function () {
  var form = document.getElementById("login"), input = document.getElementById("pw"), msg = document.getElementById("msg");
  function deny() {
    msg.textContent = "ACCESS DENIED";
    input.value = "";
    input.focus();
  }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var word = input.value.toUpperCase().replace(/[^A-Z]/g, "");
    if (!word) return deny();
    msg.style.color = "";
    msg.textContent = "VERIFYING...";
    var url = "r/" + sha256Hex(word).slice(0, 32) + ".html";
    if (location.protocol === "file:") { location.href = url; return; }
    fetch(url, { method: "HEAD", cache: "no-store" }).then(function (r) {
      if (r.ok) location.href = url; else deny();
    }).catch(deny);
  });
})();
"""


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    (OUT / "r").mkdir()
    (OUT / "index.html").write_text(index_html(), encoding="utf-8", newline="\n")
    (OUT / "r" / f"{HASH}.html").write_text(records_html(), encoding="utf-8", newline="\n")
    (OUT / "hints.html").write_text(hints_html(), encoding="utf-8", newline="\n")
    (OUT / "assets" / "style.css").write_text(CSS.lstrip(), encoding="utf-8", newline="\n")
    (OUT / "assets" / "sha256.js").write_text(SHA256_JS, encoding="utf-8", newline="\n")
    (OUT / "assets" / "login.js").write_text(LOGIN_JS, encoding="utf-8", newline="\n")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8", newline="\n")
    (OUT / "r" / "index.html").write_text(page("Meridian Institute", f"{HEADER}<main class='terminal'><p class='foot'>"
                                               "403. Access restricted.</p></main>", cls="records"), encoding="utf-8", newline="\n")
    print(f"Wrote site/ (records page r/{HASH}.html). Host the folder; turn directory listing off.")


if __name__ == "__main__":
    main()
