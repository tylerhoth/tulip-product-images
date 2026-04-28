"""
Tulip Part Images — Prep Script
================================
End-to-end prep of part images for upload to GitHub and import into Tulip.

What it does:
    1. Copies all images from the network share into a working folder
    2. Converts AVIF → PNG (lossless)
    3. Converts JPG/JPEG → PNG (lossless re-encode)
    4. Resizes anything larger than MAX_DIM using high-quality Lanczos
    5. Normalizes filenames: lowercase extensions, no spaces
    6. Reports a summary so you can spot-check before committing to git

Setup (one time):
    pip install Pillow pillow-heif

Then edit the CONFIG block below and run:
    python prep_part_images.py
"""

from pathlib import Path
import shutil
import sys
from PIL import Image
import pillow_heif

pillow_heif.register_heif_opener()

# ============== CONFIG ==============
SOURCE_DIR  = r"\\lcmfs\data\INVENTORY\LCM Store Room Files\Product Images"
WORK_DIR    = r"C:\Users\tyler.admin\CodingProject\General Scripts\tulip-product-images"
MAX_DIM     = 1200          # max width or height in pixels; set to None to disable resize
KEEP_ORIGINALS = False      # if True, keeps source files alongside the PNG output
# ====================================

SUPPORTED_INPUTS = {".avif", ".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def normalize_name(name: str) -> str:
    """Lowercase extension, replace spaces with underscores, force .png suffix."""
    stem = Path(name).stem.replace(" ", "_")
    return f"{stem}.png"


def copy_from_share(source: Path, dest: Path) -> int:
    """Copy supported image files from source to dest. Returns count copied."""
    if not source.exists():
        print(f"ERROR: Source path not reachable: {source}")
        print("  Check that you have access to the network share and the path is correct.")
        sys.exit(1)

    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    for f in source.iterdir():
        if f.is_file() and f.suffix.lower() in SUPPORTED_INPUTS:
            target = dest / f.name
            if not target.exists():
                shutil.copy2(f, target)
            count += 1
    return count


def convert_to_png(img_path: Path) -> Path:
    """Open any supported image, resize if needed, save as PNG. Returns output path."""
    img = Image.open(img_path)

    # Preserve transparency where it exists; otherwise convert to RGB
    if img.mode == "P":
        img = img.convert("RGBA")
    elif img.mode not in ("RGB", "RGBA", "L", "LA"):
        img = img.convert("RGBA" if "A" in img.mode else "RGB")

    # Resize only if larger than MAX_DIM
    if MAX_DIM and max(img.size) > MAX_DIM:
        img.thumbnail((MAX_DIM, MAX_DIM), Image.LANCZOS)

    out_path = img_path.parent / normalize_name(img_path.name)

    # Save as optimized PNG (lossless)
    img.save(out_path, "PNG", optimize=True)
    return out_path


def main():
    source = Path(SOURCE_DIR)
    work = Path(WORK_DIR)

    print(f"Source: {source}")
    print(f"Working folder: {work}\n")

    # Step 1 — Copy from share
    print("Step 1: Copying images from network share...")
    copied = copy_from_share(source, work)
    print(f"  Copied/found {copied} image files\n")

    # Step 2 — Convert + resize each one
    print("Step 2: Converting and resizing...")
    success = []
    failed = []
    skipped = []

    files = [f for f in work.iterdir()
             if f.is_file() and f.suffix.lower() in SUPPORTED_INPUTS]

    for i, img_path in enumerate(files, 1):
        try:
            out_path = convert_to_png(img_path)
            
            # If output is a different file than input, optionally remove input
            if out_path != img_path and not KEEP_ORIGINALS:
                img_path.unlink()
            
            success.append(out_path.name)
            print(f"  [{i}/{len(files)}] {img_path.name} -> {out_path.name}")
        except Exception as e:
            failed.append((img_path.name, str(e)))
            print(f"  [{i}/{len(files)}] FAILED: {img_path.name} — {e}")

    # Step 3 — Summary
    print("\n" + "=" * 50)
    print(f"Done.")
    print(f"  Successful: {len(success)}")
    print(f"  Failed:     {len(failed)}")
    if failed:
        print("\nFailed files:")
        for name, err in failed:
            print(f"  - {name}: {err}")

    # Sanity check — count final PNGs in folder
    final_pngs = list(work.glob("*.png"))
    print(f"\nTotal PNG files in {work}: {len(final_pngs)}")
    
    if final_pngs:
        # Show the 3 largest files so you can spot anything anomalous
        sized = sorted([(f, f.stat().st_size) for f in final_pngs], key=lambda x: -x[1])
        print(f"\n3 largest PNGs (sanity check for outliers):")
        for f, size in sized[:3]:
            print(f"  {f.name}: {size / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
