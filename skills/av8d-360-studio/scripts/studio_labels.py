import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C
import av8d_env

TAG_RE = re.compile(r"<[^>]+>")
DEFAULT_TO = "en-US,zh-TW,zh-CN"


def strip_html(text):
    return TAG_RE.sub("", text)


def load_lang(tdir, lang):
    path = Path(tdir) / (lang + ".json")
    if not path.is_file():
        return None
    with open(path, "r", encoding="utf-8-sig") as fh:
        data = json.load(fh)
    return data if isinstance(data, dict) else None


def resolve_dir(arg):
    if arg:
        p = Path(arg)
        if not p.is_dir():
            raise C.Av8dError("translations dir not found: %s" % arg)
        return p
    info = av8d_env.detect_studio()
    if not info["translations_dir"]:
        raise C.Av8dError("translations dir not found; use --translations-dir or AV8D_STUDIO_DIR")
    return Path(info["translations_dir"])


def entry_for(key, langs, tables):
    row = {}
    for lang in langs:
        table = tables.get(lang)
        raw = table.get(key) if table else None
        row[lang] = {"raw": raw, "text": strip_html(raw) if isinstance(raw, str) else raw}
    return {"key": key, "labels": row}


def main():
    ap = argparse.ArgumentParser(description="Look up Insta360 Studio UI strings from its translations folder.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--key", help="exact translation key")
    g.add_argument("--find", help="case-insensitive substring to search for")
    ap.add_argument("--lang", default="en-US", help="language searched by --find (default en-US)")
    ap.add_argument("--to", default=DEFAULT_TO, help="comma-separated languages to show (default %s)" % DEFAULT_TO)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--translations-dir")
    ap.add_argument("--json", action="store_true", help="print a single JSON object to stdout")
    args = ap.parse_args()

    tdir = resolve_dir(args.translations_dir)
    targets = [x.strip() for x in args.to.split(",") if x.strip()]
    needed = list(dict.fromkeys(targets + [args.lang]))
    tables = {}
    for lang in needed:
        tables[lang] = load_lang(tdir, lang)
    missing = [l for l in needed if tables[l] is None]
    if args.key is None and tables[args.lang] is None:
        raise C.Av8dError("language file not found: %s.json in %s" % (args.lang, tdir))

    if args.key is not None:
        keys = [args.key] if any(t and args.key in t for t in tables.values()) else []
        total = len(keys)
    else:
        needle = args.find.lower()
        hits = [k for k, v in tables[args.lang].items() if isinstance(v, str) and needle in strip_html(v).lower()]
        total = len(hits)
        keys = hits[: max(args.limit, 0)]
    results = [entry_for(k, targets, tables) for k in keys]

    out = {"translations_dir": str(tdir), "languages": targets, "missing_languages": missing, "total_matches": total, "results": results}
    if args.json:
        C.emit_json(out)
    else:
        for r in results:
            print(r["key"])
            for lang in targets:
                print("  %s: %s" % (lang, r["labels"][lang]["text"]))
        if total > len(results):
            print("(%d more, raise --limit)" % (total - len(results)))
        if not results:
            print("no match")
        if missing:
            print("missing language files: %s" % ", ".join(missing), file=sys.stderr)
    return C.EXIT_OK if results else C.EXIT_CHECK_FAILED


if __name__ == "__main__":
    C.main_guard(main)
