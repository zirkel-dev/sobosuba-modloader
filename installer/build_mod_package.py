from __future__ import annotations

import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD_DIR = ROOT / "mods" / "soboloader"
OUTPUT = ROOT / "outputs" / "SoboLoader-0.2.0.zip"


def main() -> None:
    manifest = json.loads((MOD_DIR / "manifest.json").read_text(encoding="utf-8"))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(MOD_DIR / "manifest.json", "manifest.json")
        for item in manifest["files"]:
            archive.write(MOD_DIR / item["source"], item["source"])
    print(OUTPUT)


if __name__ == "__main__":
    main()

