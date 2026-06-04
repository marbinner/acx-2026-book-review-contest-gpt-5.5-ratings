#!/usr/bin/env python3
"""Build static site data from the ACX grading workspace."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get("ACX_SOURCE_DIR", ROOT.parent / "acx_winner")).resolve()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def draw_preview(payload: dict, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1200, 630
    img = Image.new("RGB", (width, height), "#f6f7f2")
    draw = ImageDraw.Draw(img)

    # Background bands.
    draw.rectangle((0, 0, width, 128), fill="#24302f")
    draw.rectangle((0, 128, width, height), fill="#f6f7f2")
    draw.rectangle((0, height - 46, width, height), fill="#e8eee8")

    accent = ["#0f766e", "#c2410c", "#2563eb", "#b45309", "#be123c"]
    for i, color in enumerate(accent):
        draw.rectangle((72 + i * 76, 110, 124 + i * 76, 128), fill=color)

    draw.text((72, 34), "ACX 2026 Book Review Contest Ratings", font=font(40, True), fill="#ffffff")
    draw.text((74, 88), "GPT-5.5 subagent predictions for all 162 reviews", font=font(23), fill="#dfe7e4")

    reviews = payload["reviews"]
    top = reviews[:6]
    draw.text((72, 166), "Predicted Front-Runners", font=font(29, True), fill="#1e2422")

    y = 220
    row_title_font = font(19, True)

    def fit_text(text: str, max_width: int) -> str:
        if draw.textlength(text, font=row_title_font) <= max_width:
            return text
        ellipsis = "..."
        trimmed = text
        while trimmed and draw.textlength(trimmed + ellipsis, font=row_title_font) > max_width:
            trimmed = trimmed[:-1]
        return trimmed.rstrip() + ellipsis

    for review in top:
        score = float(review["score"])
        rank = int(review["rank"])
        title = review["title"]
        draw.rounded_rectangle((72, y, 696, y + 54), radius=8, fill="#ffffff", outline="#d4d9d5", width=1)
        draw.text((92, y + 15), f"{rank}", font=font(18, True), fill="#24302f")
        draw.text((138, y + 14), f"{score:.1f}", font=font(20, True), fill="#0f766e")
        clipped = fit_text(title, 340)
        draw.text((204, y + 14), clipped, font=row_title_font, fill="#1e2422")
        bar_w = int((score / 10) * 112)
        draw.rounded_rectangle((574, y + 20, 666, y + 29), radius=4, fill="#e0e6e0")
        draw.rounded_rectangle((574, y + 20, 574 + bar_w, y + 29), radius=4, fill="#0f766e")
        y += 64

    # Histogram.
    draw.text((760, 166), "Score Distribution", font=font(29, True), fill="#1e2422")
    bins = payload["histogram"]
    max_count = max(item["count"] for item in bins)
    x0, y0 = 765, 490
    bar_gap = 9
    bar_w = 34
    for i, item in enumerate(bins):
        h = int(item["count"] / max_count * 260)
        x = x0 + i * (bar_w + bar_gap)
        color = "#0f766e" if item["bucket"] >= 8 else "#2563eb" if item["bucket"] >= 7 else "#b45309" if item["bucket"] >= 5 else "#be123c"
        draw.rounded_rectangle((x, y0 - h, x + bar_w, y0), radius=5, fill=color)
        draw.text((x + 5, y0 + 12), str(item["bucket"]), font=font(15, True), fill="#303734")
    draw.text((764, 540), f"Mean {payload['stats']['averageScore']:.2f} - Median {payload['stats']['medianScore']:.1f}", font=font(23, True), fill="#24302f")
    draw.text((72, 588), "Shareable static leaderboard with strengths, weaknesses, predictions, tags, and source links.", font=font(20), fill="#46524e")

    img.save(out, optimize=True)


def draw_hero_panel(payload: dict, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    width, height = 980, 700
    img = Image.new("RGB", (width, height), "#f6f7f2")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, width, 96), fill="#24302f")
    draw.rectangle((0, 96, width, height), fill="#f6f7f2")
    for i, color in enumerate(["#0f766e", "#b45309", "#2563eb", "#be123c"]):
        draw.rectangle((54 + i * 54, 78, 94 + i * 54, 96), fill=color)

    draw.text((54, 30), "Prediction Board", font=font(30, True), fill="#ffffff")
    draw.text((690, 31), "162 reviews", font=font(27, True), fill="#dfe7e4")

    draw.rounded_rectangle((44, 126, 936, 522), radius=8, fill="#ffffff", outline="#d7ddd8", width=1)
    draw.text((70, 154), "Predicted Top Reviews", font=font(25, True), fill="#202422")

    title_font = font(22, True)

    def fit_text(text: str, max_width: int) -> str:
        if draw.textlength(text, font=title_font) <= max_width:
            return text
        ellipsis = "..."
        trimmed = text
        while trimmed and draw.textlength(trimmed + ellipsis, font=title_font) > max_width:
            trimmed = trimmed[:-1]
        return trimmed.rstrip() + ellipsis

    y = 204
    for review in payload["reviews"][:5]:
        score = float(review["score"])
        rank = int(review["rank"])
        draw.rounded_rectangle((70, y, 600, y + 54), radius=8, fill="#f7f9f6", outline="#dde4df", width=1)
        draw.text((88, y + 15), f"{rank}", font=font(20, True), fill="#24302f")
        draw.text((134, y + 13), f"{score:.1f}", font=font(23, True), fill="#0f766e")
        draw.text((206, y + 14), fit_text(review["title"], 294), font=title_font, fill="#202422")
        draw.rounded_rectangle((478, y + 22, 574, y + 31), radius=4, fill="#dfe7e4")
        draw.rounded_rectangle((478, y + 22, 478 + int(score / 10 * 96), y + 31), radius=4, fill="#0f766e")
        y += 62

    draw.text((660, 154), "Distribution", font=font(25, True), fill="#202422")
    bins = [item for item in payload["histogram"] if item["count"] > 0]
    max_count = max(item["count"] for item in bins)
    x0, y0 = 658, 398
    bar_w, gap = 24, 8
    for i, item in enumerate(bins):
        h = int(item["count"] / max_count * 190)
        x = x0 + i * (bar_w + gap)
        bucket = item["bucket"]
        color = "#0f766e" if bucket >= 8 else "#2563eb" if bucket >= 7 else "#b45309" if bucket >= 5 else "#be123c"
        draw.rounded_rectangle((x, y0 - h, x + bar_w, y0), radius=5, fill=color)
        draw.text((x + 4, y0 + 12), str(bucket), font=font(14, True), fill="#303734")

    stat_cards = [
        ("Mean", f"{payload['stats']['averageScore']:.2f}"),
        ("Median", f"{payload['stats']['medianScore']:.1f}"),
        ("Finalist tier", str(payload["stats"]["finalistTierCount"])),
    ]
    x = 44
    for label, value in stat_cards:
        draw.rounded_rectangle((x, 548, x + 282, 660), radius=8, fill="#ffffff", outline="#d7ddd8", width=1)
        draw.text((x + 22, 572), label, font=font(19), fill="#63706b")
        draw.text((x + 22, 602), value, font=font(35, True), fill="#202422")
        x += 310

    img.save(out, optimize=True)


def main() -> None:
    rankings_path = SOURCE / "acx_2026_rankings.csv"
    corpus_path = SOURCE / "data" / "acx_2026_corpus.jsonl"
    results_dir = SOURCE / "agent_results"

    if not rankings_path.exists():
        raise SystemExit(f"missing {rankings_path}")
    if not corpus_path.exists():
        raise SystemExit(f"missing {corpus_path}")
    if not results_dir.exists():
        raise SystemExit(f"missing {results_dir}")

    corpus_by_slug = {row["slug"]: row for row in read_jsonl(corpus_path)}
    rows: list[dict] = []
    with rankings_path.open(newline="") as f:
        for row in csv.DictReader(f):
            result = json.loads((results_dir / f"{row['slug']}.json").read_text())
            corpus = corpus_by_slug[row["slug"]]
            tags = [tag.strip() for tag in row.get("tags", "").split(";") if tag.strip()]
            rows.append(
                {
                    "rank": int(row["rank"]),
                    "score": float(row["score_1_to_10"]),
                    "confidence": row["confidence"],
                    "title": row["title"],
                    "slug": row["slug"],
                    "url": row["url"],
                    "wordCount": int(row["wordCount"]),
                    "tags": tags,
                    "strengths": result["top_strengths"],
                    "weaknesses": result["top_weaknesses"],
                    "prediction": result["one_sentence_vote_prediction"],
                    "captureIndex": int(corpus["capture_index"]),
                }
            )

    scores = [row["score"] for row in rows]
    histogram = []
    for bucket in range(1, 10):
        count = sum(1 for score in scores if bucket <= score < bucket + 1)
        histogram.append({"bucket": bucket, "count": count})
    histogram.append({"bucket": 10, "count": sum(1 for score in scores if score >= 10)})

    tag_counts: dict[str, int] = {}
    for row in rows:
        for tag in row["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1

    payload = {
        "generatedAt": "2026-06-04",
        "sourceArchive": "https://acxreviews.robennals.org/?year=2026",
        "method": "One independent GPT-5.5 subagent graded each review from 1 to 10 to predict ACX reader voting.",
        "stats": {
            "totalReviews": len(rows),
            "averageScore": round(sum(scores) / len(scores), 3),
            "medianScore": round(median(scores), 3),
            "topScore": max(scores),
            "lowestScore": min(scores),
            "finalistTierCount": sum(1 for score in scores if score >= 8),
        },
        "histogram": histogram,
        "tagCounts": sorted(tag_counts.items(), key=lambda item: (-item[1], item[0])),
        "reviews": rows,
    }

    data_dir = ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    data_js = "window.ACX_REVIEW_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    (data_dir / "reviews.js").write_text(data_js)

    draw_preview(payload, ROOT / "assets" / "social-preview.png")
    draw_hero_panel(payload, ROOT / "assets" / "hero-panel.png")

    favicon = Image.new("RGB", (128, 128), "#24302f")
    fav_draw = ImageDraw.Draw(favicon)
    fav_draw.rounded_rectangle((18, 18, 110, 110), radius=18, fill="#f6f7f2")
    fav_draw.text((32, 41), "ACX", font=font(28, True), fill="#0f766e")
    favicon.save(ROOT / "assets" / "favicon.png", optimize=True)

    print(f"wrote {len(rows)} reviews to {data_dir / 'reviews.js'}")


if __name__ == "__main__":
    main()
