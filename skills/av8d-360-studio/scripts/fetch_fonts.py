import argparse
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C

CATALOG = Path(__file__).resolve().parent.parent / "fonts" / "catalog.json"


def load_catalog(path=CATALOG):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    ids = [f["id"] for f in data["fonts"]]
    if len(ids) != len(set(ids)):
        raise C.Av8dError("duplicate font id in catalog")
    return data


def font_dir(catalog):
    return Path(os.environ.get(catalog["cache_env"]) or catalog["cache_default"]).expanduser()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve(catalog, wanted):
    by_id = {f["id"]: f for f in catalog["fonts"]}
    pairs = {p["id"]: p for p in catalog["pairs"]}
    out = []
    for w in wanted:
        if w == "all":
            out.extend(catalog["fonts"])
        elif w in by_id:
            out.append(by_id[w])
        elif w in pairs:
            out.extend([by_id[pairs[w]["zh"]], by_id[pairs[w]["en"]]])
        else:
            raise C.Av8dError(f"unknown font or pair id: {w}")
    seen, uniq = set(), []
    for f in out:
        if f["id"] not in seen:
            seen.add(f["id"])
            uniq.append(f)
    return uniq


def fetch_one(entry, dest_dir, timeout=120):
    dest = dest_dir / entry["file"]
    if dest.exists() and sha256(dest) == entry["sha256"]:
        return dest, "cached"
    if not entry["url"].startswith("https://"):
        raise C.Av8dError(f"{entry['id']}: url must be https")
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(entry["url"], timeout=timeout) as r, open(tmp, "wb") as fh:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            fh.write(chunk)
    got = sha256(tmp)
    if got != entry["sha256"]:
        tmp.unlink(missing_ok=True)
        raise C.Av8dError(f"{entry['id']}: sha256 mismatch ({got})")
    tmp.replace(dest)
    return dest, "downloaded"


def font_path(font_id, catalog=None):
    catalog = catalog or load_catalog()
    entry = resolve(catalog, [font_id])[0]
    p = font_dir(catalog) / entry["file"]
    if not p.exists():
        raise C.Av8dError(f"font {font_id} not in cache; run fetch_fonts.py {font_id}")
    return p


def main():
    C.force_utf8()
    ap = argparse.ArgumentParser(description="List or download the open-source caption fonts in fonts/catalog.json (sha256-checked).")
    ap.add_argument("ids", nargs="*", help="font ids, pair ids, or 'all'")
    ap.add_argument("--list", action="store_true", help="list fonts and pairs with cache status")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cat = load_catalog()
    d = font_dir(cat)
    if a.list or not a.ids:
        rows = [{"id": f["id"], "family": f["family"], "script": f["script"], "style": f["style"],
                 "license": f["license"], "cached": (d / f["file"]).exists()} for f in cat["fonts"]]
        if a.json:
            C.emit_json({"dir": str(d), "fonts": rows, "pairs": cat["pairs"]})
        else:
            for r in rows:
                print(f"{r['id']:<24}{'cached' if r['cached'] else '-':<8}{r['license']:<12}{r['script']:<16}{r['style']}")
            for p in cat["pairs"]:
                print(f"pair {p['id']:<19}{p['zh']} + {p['en']}  ({p['mood']})")
        return C.EXIT_OK
    d.mkdir(parents=True, exist_ok=True)
    results = []
    for entry in resolve(cat, a.ids):
        path, state = fetch_one(entry, d)
        results.append({"id": entry["id"], "path": str(path), "state": state})
        if not a.json:
            print(f"{entry['id']}: {state} -> {path}")
    if a.json:
        C.emit_json({"dir": str(d), "results": results})
    return C.EXIT_OK


if __name__ == "__main__":
    C.main_guard(main)
