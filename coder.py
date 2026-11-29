"""Code news articles by geography, media ownership and government involvement.

Usage:
    python coder.py articles.csv -o coded.csv
    python coder.py articles.csv -o coded.csv --codebook codebook.json

Input CSV needs the columns: id, outlet, title, text
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
DEFAULT_CODEBOOK = HERE / "codebook.json"


def load_codebook(path):
    with open(path, encoding="utf-8") as f:
        book = json.load(f)
    for key in ("geography", "ownership", "government"):
        if key not in book:
            raise ValueError(f"codebook is missing the '{key}' section")
    return book


def count_hits(text, keywords):
    total = 0
    for kw in keywords:
        pattern = r"\b" + re.escape(kw.lower()) + r"\b"
        total += len(re.findall(pattern, text))
    return total


def code_geography(text, geo_book):
    """Return the region with the most keyword hits, or 'Unclear'."""
    scores = {region: count_hits(text, kws) for region, kws in geo_book.items()}
    best = max(scores.values()) if scores else 0
    if best == 0:
        return "Unclear", scores
    winners = [r for r, s in scores.items() if s == best]
    if len(winners) > 1:
        return "Multiple", scores
    return winners[0], scores


def code_ownership(outlet, own_book):
    """Look the outlet up in the ownership table."""
    name = outlet.strip().lower()
    for category, outlets in own_book.items():
        if name in (o.lower() for o in outlets):
            return category
    return "Unknown"


def code_government(text, gov_book):
    """Score government involvement as None / Mentioned / Central."""
    hits = count_hits(text, gov_book["keywords"])
    if hits >= gov_book.get("central_threshold", 4):
        return "Central", hits
    if hits >= 1:
        return "Mentioned", hits
    return "None", hits


def code_article(row, book):
    text = f"{row.get('title', '')} {row.get('text', '')}".lower()
    geo, _ = code_geography(text, book["geography"])
    gov, gov_hits = code_government(text, book["government"])
    return {
        "id": row.get("id", ""),
        "outlet": row.get("outlet", ""),
        "title": row.get("title", ""),
        "geography": geo,
        "ownership": code_ownership(row.get("outlet", ""), book["ownership"]),
        "government_involvement": gov,
        "government_keyword_hits": gov_hits,
        "word_count": len(text.split()),
    }


def code_file(in_path, book):
    with open(in_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = {"id", "outlet", "title", "text"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"input CSV is missing columns: {', '.join(sorted(missing))}")
        return [code_article(row, book) for row in reader]


def write_csv(rows, out_path):
    if not rows:
        return
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def summary(rows):
    lines = [f"Articles coded: {len(rows)}"]
    for field in ("geography", "ownership", "government_involvement"):
        counts = Counter(r[field] for r in rows)
        parts = ", ".join(f"{k}: {v}" for k, v in counts.most_common())
        lines.append(f"{field}: {parts}")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="CSV of articles (id, outlet, title, text)")
    p.add_argument("-o", "--output", default="coded.csv", help="where to write the coded CSV")
    p.add_argument("--codebook", default=str(DEFAULT_CODEBOOK), help="path to a codebook JSON")
    args = p.parse_args(argv)

    try:
        book = load_codebook(args.codebook)
        rows = code_file(args.input, book)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    write_csv(rows, args.output)
    print(summary(rows))
    print(f"\nSaved to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
