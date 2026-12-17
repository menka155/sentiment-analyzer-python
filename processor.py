"""Loading, cleaning and summarising reviews."""
import csv
import html
import io
import re
from pathlib import Path

import config

TEXT_COLUMNS = ("review", "text", "comment", "content", "feedback")


def clean(text):
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>|https?://\S+", " ", text)
    text = text.replace("\u2019", "'")
    return " ".join(text.split())


def parse_content(content, suffix):
    """Turn the text of a .txt or .csv file into a list of reviews."""
    suffix = suffix.lower()
    if suffix not in (".txt", ".csv"):
        raise ValueError("Only .txt and .csv files are supported.")
    if suffix == ".txt":
        return [line for line in content.splitlines() if line.strip()]
    rows = [row for row in csv.reader(io.StringIO(content, newline="")) if row]
    if not rows:
        return []
    header = [cell.strip().lower() for cell in rows[0]]
    column = next((header.index(n) for n in TEXT_COLUMNS if n in header), None)
    if column is None:
        if len(header) > 1:
            raise ValueError(f"CSV needs a column named one of: {', '.join(TEXT_COLUMNS)}")
        column = 0  # single column without a header
    else:
        rows = rows[1:]
    return [row[column] for row in rows if len(row) > column and row[column].strip()]


def load_file(path):
    """Read a .txt (one review per line) or .csv file."""
    path = Path(path)
    if path.suffix.lower() not in (".txt", ".csv"):
        raise ValueError("Only .txt and .csv files are supported.")
    content = path.read_text(encoding="utf-8-sig", errors="replace")
    return parse_content(content, path.suffix)


def analyze_batch(analyzer, texts):
    cleaned = (clean(t) for t in texts)
    return [analyzer.analyze(t) for t in cleaned if t]


def summarize(results, top_n=3):
    total = len(results)
    counts = {label: sum(r.label == label for r in results) for label in config.LABELS}
    ranked = sorted(results, key=lambda r: r.polarity)
    return {
        "total": total,
        "counts": counts,
        "percentages": {k: 100 * v / total if total else 0.0 for k, v in counts.items()},
        "average": sum(r.polarity for r in results) / total if total else 0.0,
        "top_positive": [r for r in reversed(ranked) if r.label == "POSITIVE"][:top_n],
        "top_negative": [r for r in ranked if r.label == "NEGATIVE"][:top_n],
    }
