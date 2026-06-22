#!/usr/bin/env python3
"""Write grounded highlights and Chinese note annotations into a PDF copy."""

import argparse
import json
from pathlib import Path

import fitz


DEFAULT_COLORS = {
    "concept": (0.98, 0.78, 0.24),
    "method": (0.31, 0.67, 0.95),
    "risk": (0.94, 0.38, 0.32),
    "result": (0.35, 0.76, 0.48),
    "limitation": (0.72, 0.50, 0.88),
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--allow-missing", action="store_true")
    return parser.parse_args()


def reserve_y(used, desired, page_height):
    y = max(45.0, min(float(desired), page_height - 58.0))
    while any(abs(y - old) < 18 for old in used):
        y += 20
        if y > page_height - 58:
            y = 45.0
    used.append(y)
    return y


def get_color(category, custom_colors):
    value = custom_colors.get(category, DEFAULT_COLORS.get(category, DEFAULT_COLORS["concept"]))
    return tuple(float(component) for component in value)


def find_anchor(page, anchors, occurrence):
    for anchor in anchors:
        rects = page.search_for(anchor)
        if rects:
            if occurrence is None:
                return anchor, rects
            if 0 <= occurrence < len(rects):
                return anchor, [rects[occurrence]]
    return None, []


def main():
    args = parse_args()
    if args.output.exists() and not args.force:
        raise SystemExit(f"Output exists: {args.output}. Pass --force to replace it.")

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    annotations = plan.get("annotations", [])
    if not annotations:
        raise SystemExit("Annotation plan has no annotations.")

    doc = fitz.open(args.pdf)
    used_y = {index: [] for index in range(len(doc))}
    missing = []
    written = 0
    custom_colors = plan.get("colors", {})

    for item in annotations:
        block_id = item["id"]
        page_no = int(item["page"])
        if not 1 <= page_no <= len(doc):
            missing.append({"id": block_id, "reason": "page_out_of_range", "page": page_no})
            continue
        page = doc[page_no - 1]
        category = item.get("category", "concept")
        color = get_color(category, custom_colors)
        title = item.get("title", f"精读批注 {block_id}")
        comment = item["comment"]
        kind = item.get("kind", "highlight-note")

        if kind == "highlight-note":
            anchors = item.get("anchors") or [item.get("anchor", "")]
            anchors = [anchor for anchor in anchors if anchor]
            matched_anchor, rects = find_anchor(page, anchors, item.get("occurrence"))
            if not rects:
                missing.append({"id": block_id, "reason": "anchor_not_found", "page": page_no, "anchors": anchors})
                continue
            highlight = page.add_highlight_annot(rects)
            highlight.set_colors(stroke=color)
            highlight.set_opacity(float(item.get("opacity", 0.35)))
            highlight.set_info(title=title, content=comment, subject=category)
            highlight.update()
            desired_y = rects[0].y0
            written += 1
        elif kind == "figure-note":
            bbox = item.get("bbox")
            desired_y = bbox[1] if bbox else item.get("y", 80)
            if item.get("box_figure", False):
                if not bbox or len(bbox) != 4:
                    missing.append({"id": block_id, "reason": "missing_bbox", "page": page_no})
                    continue
                box = page.add_rect_annot(fitz.Rect(bbox))
                box.set_colors(stroke=color)
                box.set_border(width=float(item.get("box_width", 1.0)))
                box.set_info(title=title, content=comment, subject=category)
                box.update()
                written += 1
        else:
            missing.append({"id": block_id, "reason": "unknown_kind", "kind": kind})
            continue

        note_y = reserve_y(used_y[page_no - 1], desired_y, page.rect.height)
        note_x = min(page.rect.width - 27, float(item.get("note_x", page.rect.width - 27)))
        icon = item.get("icon", "Comment" if kind == "figure-note" else "Note")
        note = page.add_text_annot(fitz.Point(note_x, note_y), comment, icon=icon)
        note.set_colors(stroke=color)
        note.set_info(title=title, content=comment, subject=category)
        note.update()
        written += 1

    if missing and not args.allow_missing:
        doc.close()
        print(json.dumps({"written_before_abort": written, "missing": missing}, ensure_ascii=False, indent=2))
        raise SystemExit("Annotation anchors are missing; PDF was not written.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    metadata = dict(doc.metadata)
    metadata["subject"] = plan.get("subject", "Academic paper with source-grounded Chinese annotations")
    doc.set_metadata(metadata)
    doc.save(args.output, garbage=0, deflate=True)
    doc.close()
    print(json.dumps({"output": str(args.output.resolve()), "written": written, "missing": missing}, ensure_ascii=False))


if __name__ == "__main__":
    main()
