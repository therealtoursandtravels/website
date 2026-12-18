"""Builds js/jaya-i18n.json from strings_en.json + tr_<lang>.txt (line 'index|translation') + keywords.json."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, "..", "..")
en = json.load(open(os.path.join(H, "strings_en.json")))
t = {}
for lg in ("hi", "mr", "gu"):
    rows = {}
    for line in open(os.path.join(H, f"tr_{lg}.txt"), encoding="utf-8"):
        if "|" in line:
            i, s = line.rstrip("\n").split("|", 1); rows[int(i)] = s.strip()
    assert sorted(rows) == list(range(len(en))), lg
    for i, s in rows.items():
        assert re.findall(r"\{\w+\}", en[i]) == re.findall(r"\{\w+\}", s) or sorted(re.findall(r"\{\w+\}", en[i])) == sorted(re.findall(r"\{\w+\}", s)), (lg, i)
    t[lg] = {en[i]: s for i, s in rows.items()}
dev, guj = re.compile("[\u0900-\u097F]"), re.compile("[\u0A80-\u0AFF]")
k = {kid: [w for w in ws if not (dev.search(w) and guj.search(w))] for kid, ws in json.load(open(os.path.join(H, "keywords.json"))).items()}
src = open(os.path.join(ROOT, "js", "voice.js"), encoding="utf-8").read()
dests = json.loads(re.search(r"var DESTS=(\[.*?\]);\n", src).group(1))
a = {}
for x in dests:
    names = {t[lg].get(x["n"]) for lg in t} - {None, x["n"]}
    if names: a[x["n"]] = sorted(n.lower() for n in names)
json.dump({"t": t, "k": k, "a": a}, open(os.path.join(ROOT, "js", "jaya-i18n.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("i18n ok", {lg: len(v) for lg, v in t.items()}, len(a), "dest aliases")
