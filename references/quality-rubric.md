# Academic close-reading rubric

## Evidence labels

For every substantive note, identify which level supports it:

- **Reported fact:** directly stated observation, measurement, dataset property, or result.
- **Author inference:** interpretation supported by the paper but not independently confirmed.
- **Reviewer synthesis:** connection or implication added during close reading.
- **Limitation:** condition under which the claim may fail or become weaker.

Never rewrite an author inference as an established fact. Preserve hedging such as “may,” “likely,” “suggests,” and “cannot rule out.”

## Annotation quality

- Anchor each note to a short exact phrase on the correct page.
- Explain why the sentence matters; do not merely translate it.
- Separate method purpose from method mechanics.
- For equations, define symbols, assumptions, and failure conditions.
- For figures, state what visual evidence supports and what it does not prove.
- Connect conclusions back to methods and data rather than relying on the abstract.
- Add domain implications only as reviewer synthesis and label them clearly.

## PDF presentation

- Preserve the source PDF and write a new suffixed file.
- Use highlights plus clickable Chinese notes.
- Place icons near the right margin without obscuring text.
- Do not draw figure rectangles by default. Set `box_figure: true` only when explicitly requested.
- Avoid dense highlights covering entire pages; select the smallest phrase that grounds the note.

## Minimum deliverables

- `paper.md`: structured close-reading companion with source pointers.
- `source_map.json`: stable block IDs and page locations.
- `translation_notes.md`: extraction uncertainty and terminology decisions.
- `annotation_plan.json`: reproducible PDF annotation instructions.
- `*_annotated.pdf` or `*_中文批注版.pdf`: non-destructive annotated copy.
