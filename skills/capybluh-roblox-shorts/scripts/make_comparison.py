#!/usr/bin/env python3
"""QA Visual Comparison Grid Builders (side-by-side heroes + 3x3 Capybluh storyboard grids)."""
import os
import sys
from PIL import Image, ImageDraw


def make_storyboard_grid(frame_paths, out_path, cols=3, cell_w=360, cell_h=640, labels=None):
    rows = (len(frame_paths) + cols - 1) // cols
    grid = Image.new("RGB", (cols * cell_w, rows * cell_h), (12, 12, 12))
    draw = ImageDraw.Draw(grid)
    for i, fp in enumerate(frame_paths):
        im = Image.open(fp).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS)
        x = (i % cols) * cell_w
        y = (i // cols) * cell_h
        grid.paste(im, (x, y))
        if labels and i < len(labels):
            draw.rectangle([x + 6, y + 6, x + 150, y + 32], fill=(0, 0, 0))
            draw.text((x + 12, y + 12), labels[i], fill=(255, 255, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    grid.save(out_path)
    print(f"Saved storyboard grid: {out_path} ({grid.size})")


def make_ref_vs_ours_grid(ref_path, our_paths, our_labels, out_path, cell_w=540, cell_h=960):
    items = [(Image.open(ref_path).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS), "REF: @capybluh")]
    for p, l in zip(our_paths, our_labels):
        items.append((Image.open(p).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS), l))
    grid = Image.new("RGB", (cell_w * len(items), cell_h), (18, 18, 18))
    draw = ImageDraw.Draw(grid)
    for i, (im, lbl) in enumerate(items):
        x = i * cell_w
        grid.paste(im, (x, 0))
        draw.rectangle([x + 8, 8, x + 280, 42], fill=(0, 0, 0))
        draw.text((x + 16, 18), lbl, fill=(255, 255, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    grid.save(out_path)
    print(f"Saved comparison grid: {out_path}")
