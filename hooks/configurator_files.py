"""Copies the configurator's print files and manifest.json (build/configurator/) into the site next to the configurator
page. When no full configurator build is present, copies the metadata-only manifest from build/guide/manifest.json so
the page keeps its options and parts-to-buy list interactive without print files."""

import logging
import shutil
from pathlib import Path

log = logging.getLogger("mkdocs.hooks.configurator_files")


def on_post_build(config):
    root = Path(config.config_file_path).parent
    src = root / "build" / "configurator"
    dest = Path(config.site_dir) / "configurator" / "data"
    if (src / "manifest.json").exists():
        dest.mkdir(parents=True, exist_ok=True)
        files = [*src.glob("*.stl"), src / "manifest.json", src / "LICENSE.txt"]
        for f in files:
            shutil.copy2(f, dest / f.name)
        log.info("copied %d variant files to %s", len(files), dest)
        return
    meta = root / "build" / "guide" / "manifest.json"
    if meta.exists():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(meta, dest / "manifest.json")
        log.info("copied metadata manifest to %s", dest)
        return
    log.info("no variant files or metadata manifest: the configurator page shows none")
