#!/usr/bin/env python3
"""Verify an annotated PDF and optional close-reading artifact directory."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import fitz


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("annotated_pdf", type=Path)
    parser.add_argument("--reader-dir", type=Path)
    parser.add_argument("--min-annotations", type=int, default=1)
    parser.add_argument("--allow-figure-boxes", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    doc = fitz.open(args.annotated_pdf)
    annotation_types = []
    empty_comments = []
    for page_index, page in enumerate(doc):
        for annot in page.annots() or []:
            annotation_types.append(annot.type[1])
            if not annot.info.get("content", "").strip():
                empty_comments.append({"page": page_index + 1, "xref": annot.xref})

    errors = []
    if len(annotation_types) < args.min_annotations:
        errors.append(f"Expected at least {args.min_annotations} annotations, found {len(annotation_types)}")
    if empty_comments:
        errors.append(f"Annotations with empty comments: {empty_comments}")
    if not args.allow_figure_boxes and "Square" in annotation_types:
        errors.append("Square figure boxes found although they are disabled by default")

    if args.reader_dir:
        reader = args.reader_dir
        required = [reader / "paper.md", reader / "source_map.json", reader / "translation_notes.md"]
        missing_files = [str(path) for path in required if not path.exists()]
        if missing_files:
            errors.append(f"Missing reader files: {missing_files}")
        else:
            markdown = (reader / "paper.md").read_text(encoding="utf-8")
            source_map = json.loads((reader / "source_map.json").read_text(encoding="utf-8"))
            image_links = re.findall(r"!\[[^]]*\]\(([^)]+)\)", markdown)
            missing_images = [link for link in image_links if not (reader / link).exists()]
            if missing_images:
                errors.append(f"Missing linked images: {missing_images}")
            if not source_map.get("blocks"):
                errors.append("source_map.json has no blocks")
            if "**Original:**" not in markdown or "**中文：**" not in markdown:
                errors.append("paper.md lacks bilingual Original/Chinese blocks")

    result = {
        "pdf": str(args.annotated_pdf.resolve()),
        "pages": len(doc),
        "annotations": len(annotation_types),
        "types": dict(Counter(annotation_types)),
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
