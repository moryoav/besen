"""Build the Marketplace release ZIP from the checked-out Git commit."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "besen_local"
ASSET_NAME = f"{DOMAIN}.zip"


def build(tag: str, output_dir: Path) -> Path:
    """Package the tracked integration files at the root of the release ZIP."""
    if re.fullmatch(r"v\d+\.\d+\.\d+", tag) is None:
        raise ValueError(f"Expected a vX.Y.Z tag, got {tag!r}")

    settings = json.loads(
        subprocess.check_output(["git", "show", "HEAD:hacs.json"], cwd=ROOT)
    )
    if (
        settings.get("zip_release") is not True
        or settings.get("filename") != ASSET_NAME
    ):
        raise ValueError(f"hacs.json must select {ASSET_NAME} as the release ZIP")
    if settings.get("hide_default_branch") is not True:
        raise ValueError("hacs.json must hide the default branch for ZIP releases")

    # Archiving a subtree by itself defaults to the current time.
    timestamp = subprocess.check_output(
        ["git", "show", "-s", "--format=%cI", "HEAD"], cwd=ROOT, text=True
    ).strip()
    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / ASSET_NAME
    subprocess.run(
        [
            "git",
            "-c",
            "core.autocrlf=false",
            "-c",
            "core.eol=lf",
            "archive",
            "--format=zip",
            f"--mtime={timestamp}",
            f"--output={archive_path.resolve()}",
            f"HEAD:custom_components/{DOMAIN}",
        ],
        cwd=ROOT,
        env={**os.environ, "TZ": "UTC"},
        check=True,
    )

    with ZipFile(archive_path) as archive:
        if not {"__init__.py", "manifest.json"}.issubset(archive.namelist()):
            raise ValueError("ZIP is missing integration files at its root")
        if archive.testzip() is not None:
            raise ValueError("ZIP integrity check failed")
        manifest = json.loads(archive.read("manifest.json"))
        if manifest.get("domain") != DOMAIN or manifest.get("version") != tag[1:]:
            raise ValueError(
                f"ZIP manifest must use domain {DOMAIN} and version {tag[1:]}"
            )

    return archive_path.resolve()


def main() -> int:
    """Print the path to the verified ZIP for the release workflow."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="vX.Y.Z release tag")
    parser.add_argument("output_dir", type=Path, help="Directory for the ZIP")
    args = parser.parse_args()
    try:
        path = build(args.tag, args.output_dir)
    except (OSError, ValueError, subprocess.CalledProcessError, BadZipFile) as exc:
        sys.stderr.write(f"Release ZIP build failed: {exc}\n")
        return 1
    sys.stdout.write(f"{path}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
