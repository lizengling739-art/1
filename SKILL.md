---
name: annotating-academic-pdfs
description: Use when a user provides an academic PDF and asks for 精读、精度文献、详细批注、逐页解读、中英对照、直接在原文献或PDF上批注、可点击中文批注，或要求保留页码与原文证据定位。
---

# Annotating Academic PDFs

## Overview

Turn a supplied paper into two linked artifacts: a source-grounded close-reading companion and a non-destructive annotated PDF. Preserve the distinction between reported evidence, author inference, reviewer synthesis, and limitations.

**REQUIRED SUB-SKILLS:** Use `pdf` for PDF extraction/OCR decisions and `nature-reader` for the full-paper bilingual reader when available. Do not replace full-paper reading with an abstract-only summary.

## Output Contract

Create beside the working copy:

```text
<paper>_reader/
  paper.md
  source_map.json
  translation_notes.md
  annotation_plan.json
  assets/
  <paper>_中文批注版.pdf
```

Never overwrite the source PDF.

## Workflow

### 1. Inspect the complete PDF

Set the skill directory and extract every page:

```powershell
$skill = "$HOME/.codex/skills/annotating-academic-pdfs"
python "$skill/scripts/inspect_pdf.py" <paper.pdf> <output>/extraction --render-pages
```

Read the manifest and every page text file. If `selectable_text` is false, use `pdf` to make a searchable OCR copy. Never anchor phrases against an image-only PDF.

Process the entire paper: sections, equations, figures/tables, methods, limitations, availability statements, and conclusions. References need not be translated entry by entry.

### 2. Build the close-reading companion

Create stable IDs: `S001...` for prose, `F001...` for figures, `T001...` for tables, and `C001...` for captions.

Write `paper.md` with metadata/index, paragraph-level `**Original:**`/`**中文：**` pairs, equations and assumptions, tightly cropped figures/tables near discussion, explanatory `**批注：**`, critical evaluation, terminology, and implications for the user's work.

Write `source_map.json` with ID, page, type, topic, and asset. Record OCR gaps, uncertain crops, bibliography scope, and terminology in `translation_notes.md`.

Read `references/quality-rubric.md` before interpreting claims. Preserve hedging. Explicitly label reviewer-added connections as synthesis rather than attributing them to the authors.

### 3. Create the annotation plan

Use `references/annotation-plan.schema.json` as the shape for `annotation_plan.json`.

Select short, exact, unique phrases and add fallback anchors for line wrapping or ligatures. Explain significance, evidence strength, assumptions, and limits in concise popup comments.

Use categories consistently:

Use `concept`, `method`, `risk`, `result`, and `limitation` consistently.

For figures use `kind: "figure-note"`. Keep `box_figure: false` by default so no large rectangle obscures the page. Add a box only when the user explicitly requests one.

### 4. Write annotations into a copy

```powershell
python "$skill/scripts/annotate_pdf.py" `
  <paper.pdf> <output>/annotation_plan.json `
  <output>/<paper>_中文批注版.pdf
```

Require `missing: []`. Fix anchors instead of using `--allow-missing`. Use `--force` only on generated copies.

### 5. Verify before completion

```powershell
python "$skill/scripts/verify_outputs.py" `
  <output>/<paper>_中文批注版.pdf `
  --reader-dir <output> --min-annotations <expected-minimum>
```

Render one text-heavy and one figure-heavy annotated page. Confirm Chinese encoding, correct highlights, unobstructed icons, no default figure boxes, valid image links/JSON, and stable IDs.

## Common Mistakes

- **Summary instead of close reading:** process every substantive section and retain source anchors.
- **Translation mistaken for annotation:** explain strength, assumptions, and consequences.
- **Inference presented as fact:** preserve hedging.
- **Anchor missing:** fix page/phrase; never silently relocate.
- **Huge highlights:** select the smallest grounding phrase.
- **Image rectangles:** keep `box_figure: false` by default.
- **Count-only validation:** inspect rendered pages.
