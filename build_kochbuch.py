"""Build the printable A4 cookbook kochbuch.html from rezepte.yaml.

Usage: python3 build_kochbuch.py [rezepte.yaml] [kochbuch.html]
"""
import base64, sys, yaml, html, pathlib

BOOK = "Look's Yummy!"
COVER = base64.b64encode(pathlib.Path(__file__).with_name("cover.jpg").read_bytes()).decode("ascii")
SRC = sys.argv[1] if len(sys.argv) > 1 else "rezepte.yaml"
OUT = sys.argv[2] if len(sys.argv) > 2 else "kochbuch.html"
d = yaml.safe_load(open(SRC))

# Numbers are positions in rezepte.yaml; reordering or inserting recipes there requires updating them.
KOCHEN = [
    ("Reis & Getreide", [0, 1, 7, 3, 56]),
    ("Nudeln, Gnocchi & Spätzle", [17, 46, 47, 20, 5, 49, 35, 34]),
    ("Kartoffeln & Knödel", [24, 48, 51, 32, 53]),
    ("Currys & Chili", [2, 31, 44, 52, 21]),
    ("Gemüse, Tofu & Eier", [4, 16, 45, 30, 55, 38]),
    ("Süßes & Desserts", [6, 22, 50]),
]
BACKEN = [
    ("Brot", [8, 9, 10, 37]),
    ("Brötchen & Kleingebäck", [12, 13, 14, 26, 27, 33]),
    ("Pizza & Fladen", [11, 36, 23, 28]),
    ("Kuchen, Torten & Süßgebäck", [18, 39, 40, 15, 25]),
    ("Plätzchen & Kekse", [19, 29, 41, 43, 42]),
]
used = [i for _, g in KOCHEN + BACKEN for i in g]
# 54 is a second scan of the identical Kartoffelgratin printout (32), so it is printed once.
DUPLICATE = {54}
assert sorted(used + list(DUPLICATE)) == list(range(len(d))), "every recipe exactly once"

SUBTITLE = {26: "Notiz: halbe Menge Streusel", 27: "Notiz: Streusel je 175 g", 41: "einfach backen", 43: "Backen macht glücklich"}

for part in (KOCHEN, BACKEN):
    for _, g in part:
        g.sort(key=lambda i: d[i]["title"].lower())

e = lambda s: html.escape(str(s))

def hw(text):
    return f'<span class="hw">✎ {e(text)}</span>'

def recipe_page(i, group, pno):
    r = d[i]
    out = [f'<section class="page recipe" id="r{i}"><div class="content">']
    out.append(f'<div class="group">{e(group)}</div><h2>{e(r["title"])}</h2>')
    if i in SUBTITLE: out.append(f'<p class="subt">{e(SUBTITLE[i])}</p>')
    meta = []
    if r.get("servings"): meta.append(f'<b>Menge:</b> {e(r["servings"])}')
    if r.get("time"): meta.append(f'<b>Zeit:</b> {e(r["time"])}')
    if r.get("source"): meta.append(f'<b>Quelle:</b> {e(r["source"])}')
    if r.get("handwritten_recipe"): meta.append('<span class="hwbadge">handschriftliches Rezept</span>')
    if meta: out.append('<p class="meta">' + " · ".join(meta) + "</p>")
    for n in r.get("handwritten_notes", []):
        out.append(f'<p class="note">{hw(n)}</p>')
    out.append('<div class="cols"><div class="ing"><h3>Zutaten</h3>')
    for n in r.get("ingredients_handwritten", []):
        out.append(f'<p class="note">{hw(n)}</p>')
    out.append("<table>")
    for g in r.get("ingredients", []):
        if g.get("group"): out.append(f'<tr><td colspan="2"><h4>{e(g["group"])}</h4></td></tr>')
        for it in g["items"]:
            name = e(it["name"])
            if it.get("note"): name += f' <span class="inote">({e(it["note"])})</span>'
            if it.get("handwritten"): name += "<br>" + hw(it["handwritten"])
            out.append(f'<tr><td class="amt">{e(it.get("amount") or "")}</td><td>{name}</td></tr>')
    out.append("</table>")
    out.append('</div><div class="steps"><h3>Zubereitung</h3>')
    steps = r.get("steps", [])
    if steps:
        out.append("<ol>")
        for s in steps:
            if isinstance(s, dict):
                out.append(f'<li>{e(s["text"])}<br>{hw(s["handwritten"])}</li>')
            else:
                out.append(f"<li>{e(s)}</li>")
        out.append("</ol>")
    else:
        out.append('<p class="empty">Keine Zubereitung notiert.</p>')
    if r.get("tips"):
        out.append('<h3>Tipps</h3><ul class="tips">' + "".join(f"<li>{e(t)}</li>" for t in r["tips"]) + "</ul>")
    out.append("</div></div></div>")
    out.append(f'<footer><span>{e(group)}</span><span>{pno}</span></footer></section>')
    return "".join(out)

def index_page(title, sub, part, pages, extra=""):
    out = [f'<section class="page index"><div class="content"><h1>{e(title)}</h1>']
    if sub: out.append(f'<p class="sub">{e(sub)}</p>')
    out.append('<div class="idx">')
    for gname, g in part:
        out.append(f'<div class="igroup"><h3>{e(gname)}</h3>')
        for i in g:
            out.append(f'<a href="#r{i}"><span class="t">{e(d[i]["title"])}{" <i>(" + e(SUBTITLE[i]) + ")</i>" if i in SUBTITLE else ""}</span><span class="dots"></span><span class="p">{pages[i]}</span></a>')
        out.append("</div>")
    out.append("</div>" + extra + "</div>")
    out.append(f'<footer><span>{e(title)}</span><span>{pages["_self"]}</span></footer></section>')
    return "".join(out)

pk, pb = {"_self": 1}, {}
n = 2
for _, g in KOCHEN:
    for i in g: pk[i] = n; n += 1
pb["_self"] = n; n += 1
for _, g in BACKEN:
    for i in g: pb[i] = n; n += 1

cover = (
    '<section class="page cover">'
    '<p class="sub">Kochen &amp; Backen</p>'
    f'<h1 lang="en">{e(BOOK)}</h1>'
    f'<img class="art" src="data:image/jpeg;base64,{COVER}" '
    'alt="Ein australischer Junge winkt im Wald und hält eine Schale Gnocchi in orangefarbener Soße.">'
    '</section>'
)
body = [cover, index_page("Inhalt", "Kochen", KOCHEN, pk,
                   f'<p class="jump"><a href="#backen">Backen – eigenes Verzeichnis<span class="dots"></span><span class="p">{pb["_self"]}</span></a></p>')]
for gname, g in KOCHEN:
    body += [recipe_page(i, gname, pk[i]) for i in g]
body.append(index_page("Backen", "Brot, Brötchen, Pizza, Kuchen & Plätzchen", BACKEN, pb).replace('<section class="page index">', '<section class="page index" id="backen">', 1))
for gname, g in BACKEN:
    body += [recipe_page(i, "Backen · " + gname, pb[i]) for i in g]

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: #d9d6d0; font: 10.5pt/1.4 "Helvetica Neue", Arial, sans-serif; color: #1d1d1b; }
.page { width: 210mm; height: 297mm; margin: 8mm auto; background: #fff; position: relative;
        padding: 16mm 16mm 20mm; overflow: hidden; break-after: page; page-break-after: always;
        box-shadow: 0 1px 6px rgba(0,0,0,.25); }
.content { height: 100%; overflow: hidden; }
footer { position: absolute; left: 16mm; right: 16mm; bottom: 9mm; display: flex; justify-content: space-between;
         font-size: 8.5pt; color: #777; border-top: .3mm solid #ccc; padding-top: 2mm; }
h1, h2 { font-family: Georgia, "Times New Roman", serif; font-weight: normal; margin: 0; }
h1 { font-size: 30pt; } .sub { color: #8a4b1f; margin: 1mm 0 8mm; font-size: 12pt; }
h2 { font-size: 21pt; line-height: 1.15; margin-bottom: 2mm; }
.group { text-transform: uppercase; letter-spacing: .12em; font-size: 8pt; color: #8a4b1f; margin-bottom: 1.5mm; }
.meta { font-size: .85em; color: #555; margin: 0 0 3mm; }
h3 { font-size: .8em; text-transform: uppercase; letter-spacing: .1em; color: #8a4b1f; margin: 0 0 2mm;
     border-bottom: .3mm solid #e2d5c8; padding-bottom: 1mm; }
h4 { font-size: 1em; margin: 2.5mm 0 .5mm; text-align: left; }
.cols { display: grid; grid-template-columns: 38% 1fr; gap: 8mm; margin-top: 4mm; }
table { border-collapse: collapse; width: 100%; font-size: .95em; }
td { padding: .6mm 0; vertical-align: top; }
td.amt { white-space: nowrap; padding-right: 2.5mm; text-align: right; font-weight: 600; width: 1%; }
.inote { color: #666; font-size: .9em; }
ol { margin: 0; padding-left: 5.5mm; } ol li { margin-bottom: 1.8mm; }
ul.tips { margin: 0; padding-left: 5mm; font-size: .92em; color: #333; } .steps h3 + ol + h3, .steps h3:not(:first-child) { margin-top: 4mm; }
.hw { font-family: "Bradley Hand", "Segoe Print", "Comic Sans MS", cursive; color: #1f4fa0; font-size: 1.05em; }
.note { margin: 0 0 2mm; } .hwbadge { color: #1f4fa0; font-style: italic; }
.empty { color: #888; font-style: italic; }
.idx { columns: 2; column-gap: 10mm; }
.igroup { break-inside: avoid; margin-bottom: 5mm; }
.idx a, .jump a { display: flex; align-items: flex-end; color: inherit; text-decoration: none; font-size: 9.5pt; padding: .5mm 0; }
.idx .t { max-width: 80%; } .dots { flex: 1; border-bottom: .3mm dotted #aaa; margin: 0 1.5mm 1.2mm; }
.idx i { color: #777; font-style: normal; font-size: .9em; } .subt { margin: -1mm 0 2mm; color: #8a4b1f; font-style: italic; }
.p { font-weight: 600; }
.jump { margin-top: 8mm; border-top: .3mm solid #e2d5c8; padding-top: 3mm; } .jump a { font-size: 11pt; }
.cover { display: flex; flex-direction: column; align-items: center; justify-content: center;
         padding: 16mm; background: #fff4df; color: #193d32; text-align: center; }
.cover::before { content: ""; position: absolute; inset: 8mm; border: .35mm solid #b97143; pointer-events: none; }
.cover .sub { margin: 0 0 4mm; color: #834121; font-size: 11pt; font-weight: 700;
              letter-spacing: .24em; text-transform: uppercase; }
.cover h1 { font-size: 62pt; font-weight: 700; letter-spacing: -.035em; line-height: 1; margin: 0 0 10mm; }
.cover .art { display: block; width: 151mm; height: 212mm; object-fit: cover; object-position: center top;
              border: .35mm solid #b97143; border-radius: 75.5mm 75.5mm 2mm 2mm / 21mm 21mm 2mm 2mm; }
@media print { body { background: none; } .page { margin: 0; box-shadow: none; } }
"""

# Shrinks text on any page whose content would overflow its A4 sheet, so each recipe stays on one page.
JS = """
function fit(){document.querySelectorAll('.page .content').forEach(c=>{
  let s=10.5; c.style.fontSize=s+'pt';
  while(c.scrollHeight>c.clientHeight+1 && s>6.5){s-=.25;c.style.fontSize=s+'pt';}
});}
window.addEventListener('load',fit); window.addEventListener('beforeprint',fit);
"""

doc = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(BOOK)}</title><style>{CSS}</style></head>
<body>{''.join(body)}<script>{JS}</script></body></html>
"""
open(OUT, "w").write(doc)
print("pages:", n - 1)
