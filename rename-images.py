"""
Remove '-2' suffix from PNG filenames.
Renames "LCM000462-2.png" -> "LCM000462.png"

Behavior:
- Only touches files ending in '-2.png' (case-insensitive)
- Detects collisions: if "LCM000462.png" already exists, it WON'T overwrite —
  it reports the conflict so you can decide what to do
- Dry run by default (set DRY_RUN = False to actually rename)
"""

from pathlib import Path

# ============== CONFIG ==============
TARGET_DIR = r"C:\Users\tyler.admin\CodingProject\General Scripts\tulip-product-images"
DRY_RUN    = False   # set to False to actually perform the renames
# ====================================


def main():
    folder = Path(TARGET_DIR)
    if not folder.exists():
        print(f"ERROR: Folder not found: {folder}")
        return

    candidates = [f for f in folder.glob("*.png") if f.stem.endswith("-2")]
    
    if not candidates:
        print("No files ending in '-2.png' found. Nothing to do.")
        return

    print(f"Found {len(candidates)} files to rename.\n")
    
    renamed = 0
    conflicts = []
    
    for f in candidates:
        new_name = f.stem[:-2] + f.suffix   # strip the last 2 chars ('-2') from stem
        new_path = f.with_name(new_name)
        
        if new_path.exists():
            conflicts.append((f.name, new_name))
            print(f"  CONFLICT: {f.name} -> {new_name}  (target already exists, skipping)")
            continue
        
        if DRY_RUN:
            print(f"  [DRY RUN] {f.name} -> {new_name}")
        else:
            f.rename(new_path)
            print(f"  Renamed: {f.name} -> {new_name}")
        renamed += 1

    print("\n" + "=" * 50)
    if DRY_RUN:
        print(f"DRY RUN: would rename {renamed} files")
        print(f"Set DRY_RUN = False at the top of the script to actually perform renames.")
    else:
        print(f"Renamed {renamed} files")
    
    if conflicts:
        print(f"\n{len(conflicts)} conflicts (target name already exists):")
        for old, new in conflicts:
            print(f"  - {old} would have become {new}")
        print("\nResolve these manually — likely duplicates of the same part.")


if __name__ == "__main__":
    main()