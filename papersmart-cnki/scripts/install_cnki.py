"""Check an existing Zotero translators folder and optionally add CNKI Search."""
import argparse
import json
import re
import sys
from pathlib import Path

ASSET = Path(__file__).resolve().parents[1] / "assets" / "CNKI Search.js"
BASE_ID = "9b2409a0-34b1-480c-a9e0-1bda74eadcd7"


def translator_id(text):
    header, _ = json.JSONDecoder().raw_decode(text.lstrip())
    return header.get("translatorID") if isinstance(header, dict) else None


def check(folder, install):
    if not folder.is_dir() or folder.name.lower() != "translators":
        raise ValueError("Select the existing translators folder in your Zotero data directory.")
    base = folder / "CNKI.js"
    if not base.is_file():
        raise ValueError("Missing CNKI.js. Install the compatible base translator first.")
    source = base.read_text(encoding="utf-8-sig")
    if translator_id(source) != BASE_ID or not re.search(
        r"\bexports\s*=\s*\{[^}]*\bscrapeMain\b", source
    ):
        raise ValueError("The CNKI.js ID or scrapeMain export is incompatible. See SKILL.md.")
    asset = ASSET.read_bytes()
    search_id = translator_id(asset.decode("utf-8-sig"))
    target = folder / ASSET.name
    if target.is_symlink():
        raise ValueError("Target is a symbolic link. Check the folder manually.")
    for file in folder.glob("*.js"):
        if file == target or file.is_symlink() or not file.is_file():
            continue
        with file.open(encoding="utf-8-sig", errors="replace") as stream:
            header = stream.read(16384)
        try:
            existing = translator_id(header)
        except json.JSONDecodeError:
            continue
        if existing == search_id:
            raise ValueError(f"Translator ID already present in {file.name}. No changes made.")
    if target.exists():
        if target.read_bytes().replace(b"\r\n", b"\n") == asset.replace(b"\r\n", b"\n"):
            return "Already installed. No changes made."
        raise ValueError("CNKI Search.js differs. Back it up and review before replacing it.")
    if not install:
        return "Ready. No changes made. Close Zotero before using --install."
    with target.open("xb") as stream:
        stream.write(asset)
    if target.read_bytes() != asset:
        raise OSError("File verification failed. Inspect CNKI Search.js before restarting Zotero.")
    return "Installed CNKI Search.js. Restart Zotero and reload the CNKI results page."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Path to the existing Zotero translators directory")
    parser.add_argument("--install", action="store_true", help="Add the translator while Zotero is closed")
    args = parser.parse_args()
    try:
        print(check(args.folder.expanduser(), args.install))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
