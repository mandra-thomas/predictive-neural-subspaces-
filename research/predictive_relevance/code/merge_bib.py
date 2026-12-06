"""Merge the per-area verified BibTeX files (bib/0*.bib) into references.bib.

Entries are de-duplicated by DOI (case-insensitive), then by arXiv id, then by normalised title (letters and
digits only), then by citation key. When two areas verified
the same work, the first entry (in area order) is kept and every duplicate key is recorded in
code/out/bib_merge_report.json, so citations made with a dropped key can be remapped. Keys that collide while
pointing to different works are renamed with a suffix and reported. No field is edited.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def entries(text):
    out, i = [], 0
    while (j := text.find("@", i)) != -1:
        m = re.match(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text[j:])
        if not m:
            i = j + 1
            continue
        depth, k = 0, j + text[j:].find("{")
        while k < len(text):
            depth += {"{": 1, "}": -1}.get(text[k], 0)
            if depth == 0:
                break
            k += 1
        out.append((m.group(1).lower(), m.group(2), text[j:k + 1]))
        i = k + 1
    return out


def field(body, name):
    m = re.search(rf"\b{name}\s*=\s*[{{\"](.+?)[}}\"]\s*,?\s*\n", body, re.I | re.S)
    return m.group(1).strip().lower() if m else None


def main():
    seen_doi, seen_arxiv, seen_title, seen_key, kept, report = {}, {}, {}, {}, [], {"duplicates": [], "renamed": []}
    for f in sorted((ROOT / "bib").glob("0*.bib")):
        for typ, key, body in entries(f.read_text()):
            if typ in ("comment", "string", "preamble"):
                continue
            doi = field(body, "doi")
            arx = field(body, "eprint") or (re.search(r"arxiv[.:/ ]*(?:abs/)?(\d{4}\.\d{4,5})", body, re.I) or [None, None])[1]
            t = field(body, "title")
            tnorm = re.sub(r"[^a-z0-9]", "", t) if t else None
            dup = (doi and seen_doi.get(doi)) or (arx and seen_arxiv.get(arx)) or (tnorm and seen_title.get(tnorm))
            if dup:
                report["duplicates"].append({"kept": dup, "dropped": key, "from": f.name})
                continue
            if key in seen_key:
                new = f"{key}_{f.stem[:2]}"
                report["renamed"].append({"old": key, "new": new, "from": f.name})
                body = body.replace(key, new, 1)
                key = new
            seen_key[key] = f.name
            if doi:
                seen_doi[doi] = key
            if arx:
                seen_arxiv[arx] = key
            if tnorm:
                seen_title[tnorm] = key
            kept.append(body)
    header = ("% Verified bibliography for the predictive-relevance methods review (research/predictive_relevance).\n"
              "% Merged by code/merge_bib.py from bib/0*.bib. Every entry was checked by an area agent against the\n"
              "% URL or DOI in its note field, which also gives the reading level ([FULL] or [ABSTRACT]).\n\n")
    (ROOT / "references.bib").write_text(header + "\n\n".join(kept) + "\n")
    report["n_entries"] = len(kept)
    (ROOT / "code" / "out" / "bib_merge_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()}))


if __name__ == "__main__":
    main()
