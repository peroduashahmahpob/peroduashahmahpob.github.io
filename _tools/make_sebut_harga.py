#!/usr/bin/env python3
"""Isi data /sebut-harga/ (kalkulator semua model) dari /quotation/<model>/index.html.
Jalankan semula selepas ubah harga/insurans/kadar dalam mana-mana page quotation."""
import re, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ["axia", "bezza", "myvi", "ativa", "alza", "traz", "aruz"]
models = []
for slug in ORDER:
    src = (ROOT / "quotation" / slug / "index.html").read_text(encoding="utf-8")
    name = re.search(r'const MODEL = "([^"]+)"', src).group(1)
    rate = float(re.search(r"const RATE = ([\d.]+)", src).group(1))
    img = re.search(r'id="carimg" src="([^"]+)"', src).group(1)
    block = re.search(r"const VARIANTS = \[(.*?)\];", src, re.S).group(1)
    variants = []
    for obj in re.findall(r"\{([^{}]+)\}", block):
        v = {}
        for k, val in re.findall(r'(\w+):\s*("[^"]*"|[\d.]+)', obj):
            v[k] = json.loads(val) if val.startswith('"') else float(val)
        v.pop("id", None)
        variants.append(v)
    models.append({"slug": slug, "name": name, "rate": rate, "img": img, "variants": variants})

data = "    const MODELS = " + json.dumps(models, ensure_ascii=False, indent=None, separators=(", ", ": ")).replace("}, {\"slug\"", "},\n      {\"slug\"") + ";\n"
page = ROOT / "sebut-harga" / "index.html"
html = page.read_text(encoding="utf-8")
html = re.sub(r"(// ==DATA START==[^\n]*\n).*?(    // ==DATA END==)", lambda m: m.group(1) + data + m.group(2), html, flags=re.S)
page.write_text(html, encoding="utf-8")
print("OK:", ", ".join(f"{m['name']} ({len(m['variants'])} varian, {m['rate']}%)" for m in models))
