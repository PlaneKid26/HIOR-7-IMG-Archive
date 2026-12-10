#!/usr/bin/env python3
"""Renames images using the capture time printed across the top of each picture."""
import io, re, subprocess
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageOps

STAMP = re.compile(r"([A-Z][a-z]+)\s+(\d{1,2})\s*[,.]?\s*(\d{4})\s+(\d{1,2})\s*:\s*(\d{2})\s*([AP])M")

def capture_time(path):
    img = Image.open(path).convert("L")
    strip = img.crop((0, 0, img.width, img.height * 5 // 100))   # just the top 5%
    strip = ImageOps.invert(strip).resize((strip.width * 2, strip.height * 2))
    buf = io.BytesIO()
    strip.save(buf, "PNG")
    text = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "7"],
                          input=buf.getvalue(), capture_output=True, check=True).stdout.decode()
    print(f"Read from {path.name}: {text.strip()}")
    m = STAMP.search(text)
    if not m:
        return None
    month, day, year, hour, minute, ap = m.groups()
    return datetime.strptime(f"{month} {day} {year} {hour} {minute} {ap}M", "%B %d %Y %I %M %p")

# Only files still named by download time
for path in sorted(Path("images").glob("hydra_????-??-??_??-??-??.jpg")):
    try:
        taken = capture_time(path)
        downloaded = datetime.strptime(path.stem, "hydra_%Y-%m-%d_%H-%M-%S")
        if taken is None or taken > downloaded:   # unreadable or impossible: keep the old name
            print(f"Kept {path.name}: no believable time found")
            continue
        stem = f"hydra_{taken:%Y-%m-%d_%H-%M}_ET"
        new, n = path.with_name(stem + ".jpg"), 2
        while new.exists():
            new, n = path.with_name(f"{stem}-{n}.jpg"), n + 1
        path.rename(new)
        print(f"{path.name} -> {new.name}")
    except Exception as e:
        print(f"Skipped {path.name}: {e}")
