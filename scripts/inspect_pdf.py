#!/usr/bin/env python3
"""Extract page-grounded text and layout metadata from an academic PDF."""

import argparse
import json
from pathlib import Path

import fitz


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--render-pages", action="store_true")
    parser.add_argument("--dpi", type=int, default=144)
    return parser.parse_args()


def main():
    args = parse_args()
    output = args.output_dir.resolve()
    pages_dir = output / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    previews_dir = output / "page_previews"
    if args.render_pages:
        previews_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(args.pdf)
    manifest = {
        "source_pdf": str(args.pdf.resolve()),
        "page_count": len(doc),
        "metadata": doc.metadata,
        "pages": [],
    }
    total_chars = 0

    for index, page in enumerate(doc):
        page_no = index + 1
        text = page.get_text("text", sort=True)
        total_chars += len(text)
        text_file = pages_dir / f"page-{page_no:03d}.txt"
        text_file.write_text(text, encoding="utf-8")

        images = []
        for item in page.get_image_info(xrefs=True):
            images.append({
                "xref": item.get("xref", 0),
                "bbox": [round(value, 3) for value in item["bbox"]],
                "width": item["width"],
                "height": item["height"],
            })

        entry = {
            "page": page_no,
            "width": page.rect.width,
            "height": page.rect.height,
            "text_file": str(text_file.relative_to(output)).replace("\\", "/"),
            "text_chars": len(text),
            "images": images,
        }
        if args.render_pages:
            scale = args.dpi / 72
            preview = previews_dir / f"page-{page_no:03d}.png"
            page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).save(preview)
            entry["preview"] = str(preview.relative_to(output)).replace("\\", "/")
        manifest["pages"].append(entry)

    manifest["total_text_chars"] = total_chars
    manifest["selectable_text"] = total_chars >= max(100, len(doc) * 50)
    manifest_path = output / "page_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "manifest": str(manifest_path),
        "pages": len(doc),
        "text_chars": total_chars,
        "selectable_text": manifest["selectable_text"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
