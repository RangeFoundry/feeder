"""MkDocs hook for BuildGuide core 0.4.0 (vendor/buildguide-0.4.0.tar.gz).

Validates build/guide/buildguide.json against the vendored JSON Schema, injects the BuildGuide stylesheet, data and
script into pages that contain a `data-buildguide` element, and extracts the vendored assets into site/assets/buildguide/.
"""

import hashlib
import html
import importlib
import json
import logging
import math
import posixpath
import re
import tarfile
from html.parser import HTMLParser
from pathlib import Path

log = logging.getLogger("mkdocs.hooks.buildguide")

ARCHIVE_NAME = "buildguide-0.4.0.tar.gz"
ARCHIVE_PREFIX = "buildguide-0.4.0/"
SCHEMA_MEMBER = f"{ARCHIVE_PREFIX}buildguide.schema.json"
SKIP_ASSETS = {"buildguide-check.mjs", "buildguide.schema.json"}
CLOSED = re.compile(r"\s*</div>")

_state: dict = {"guide": None, "pages": set()}


class _Divs(HTMLParser):
    """Opening tags of <div> elements in a page: (start, end, attrs)."""

    def __init__(self, text: str):
        super().__init__(convert_charrefs=False)
        self.lines = [0] + [m.end() for m in re.finditer("\n", text)]
        self.found: list[tuple[int, int, dict[str, str]]] = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "div":
            return
        line, col = self.getpos()
        start = self.lines[line - 1] + col
        values: dict[str, str] = {}
        for name, value in attrs:
            values.setdefault(name, "" if value is None else value)
        self.found.append((start, start + len(self.get_starttag_text() or ""), values))


def _finite(value: object) -> bool:
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, dict):
        return all(_finite(item) for item in value.values())
    if isinstance(value, list):
        return all(_finite(item) for item in value)
    return True


def _verify_archive(vendor_dir: Path) -> Path:
    archive = vendor_dir / ARCHIVE_NAME
    sums = vendor_dir / "buildguide-0.4.0.SHA256SUMS"
    expected = ""
    for line in sums.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == ARCHIVE_NAME:
            expected = parts[0]
            break
    if not expected:
        raise ValueError(f"{sums}: missing checksum for {ARCHIVE_NAME}")
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"{archive}: sha256 mismatch ({actual} != {expected})")
    return archive


def load_schema(root: Path) -> dict:
    """Read buildguide.schema.json from the checksum-verified vendored core archive."""
    archive = _verify_archive(root / "vendor")
    with tarfile.open(archive, "r:gz") as tf:
        member = tf.extractfile(SCHEMA_MEMBER)
        if member is None:
            raise ValueError(f"{archive}: missing {SCHEMA_MEMBER}")
        return json.loads(member.read().decode("utf-8"))


def _check_assembly(asm: dict) -> list[str]:
    found: list[str] = []
    models = asm.get("models") or {}
    step_ids = {s["id"] for s in asm.get("steps") or []}
    part_ids = {p["id"] for p in asm.get("parts") or []}
    for p in asm.get("parts") or []:
        if p["model"] not in models:
            found.append(f"assembly.{p['id']}: no model {p['model']}")
        if p["step"] not in step_ids:
            found.append(f"assembly.{p['id']}: no step {p['step']}")
    for i, f in enumerate(asm.get("fasteners") or [], 1):
        if f["model"] not in models:
            found.append(f"assembly: fastener {i} has no model {f['model']}")
        if f["host"] not in part_ids:
            found.append(f"assembly: fastener {i} has no host part {f['host']}")
    return found


def validate_guide(data: dict, root: Path) -> list[str]:
    """Return schema and cross-reference problems in `data` against BuildGuide 0.4.0."""
    if not isinstance(data, dict):
        return ["not a guide object"]
    if not _finite(data):
        return ["NaN or Infinity is not valid in a guide"]
    schema = load_schema(root)
    validator_cls = importlib.import_module("jsonschema").Draft202012Validator
    errors = sorted(validator_cls(schema).iter_errors(data), key=lambda e: e.json_path)
    if errors:
        return [f"{e.json_path}: {e.message}" for e in errors]
    asm = data.get("assembly")
    return _check_assembly(asm) if isinstance(asm, dict) else []


def _rel_url(target: str, page_url: str) -> str:
    base = posixpath.dirname(page_url) if page_url and not page_url.endswith("/") else page_url.rstrip("/")
    rel = posixpath.relpath(target.rstrip("/"), base or ".")
    return ("" if rel == "." else rel.rstrip("/") + "/") if target.endswith("/") else rel


def _known(guide: dict, view: str, key: str | None) -> bool:
    boards = guide.get("boards") or {}
    if view == "guide":
        keys = (key or "").split() or [*(k for k in ("bom", "steps", "assembly") if k in guide), *boards]
        return bool(keys) and all(k in guide if k in ("bom", "steps", "assembly") else k in boards for k in keys)
    if view in ("bom", "steps", "assembly"):
        return view in guide
    return view == "board" and key in boards


def on_config(config):
    root = Path(config.config_file_path).parent
    data_path = root / "build" / "guide" / "buildguide.json"
    if not data_path.exists():
        raise FileNotFoundError(f"{data_path} is missing: run `python build.py --no-test --guide` first")
    guide = json.loads(data_path.read_text(encoding="utf-8"))
    if problems := validate_guide(guide, root):
        raise ValueError(f"{data_path}:\n" + "\n".join(problems))
    if isinstance(guide.get("assembly"), dict):
        asm_dir = root / "guide" / "generated" / "assembly"
        missing = [rel for rel in (guide["assembly"].get("models") or {}).values() if not (asm_dir / rel).is_file()]
        if missing:
            raise FileNotFoundError(f"missing assembly models in {asm_dir}: {', '.join(missing[:5])}")
    _state["guide"] = guide
    config.watch.append(str(data_path))


def on_pre_build(config):  # noqa: ARG001
    _state["pages"] = set()


def on_page_content(output, page, config, files):  # noqa: ARG001
    guide = _state["guide"]
    for _, _, attrs in _Divs(output).found:
        view = attrs.get("data-buildguide")
        if view is None:
            continue
        key = attrs.get("data-board")
        if not view:
            log.warning("%s: data-buildguide has no value", page.file.src_uri)
        elif not _known(guide, view, key):
            log.warning("%s: no guide component %s%s", page.file.src_uri, view, f" {key}" if key else "")
        _state["pages"].add(page.file.src_uri)
    return output


def _add_noscript(output: str) -> str:
    for _, end, attrs in reversed(_Divs(output).found):
        if "data-buildguide" in attrs and CLOSED.match(output, end):
            output = output[:end] + "<noscript>This guide needs JavaScript.</noscript>" + output[end:]
    return output


def on_post_page(output, page, config):
    if page.file.src_uri not in _state["pages"]:
        return output
    core = _rel_url("assets/buildguide/", page.url)
    assets = _rel_url("assets/", page.url)
    models = _rel_url("generated/assembly/", page.url)
    styles = f'<link rel="stylesheet" href="{html.escape(core)}buildguide.css">'
    data = html.escape(json.dumps(_state["guide"], separators=(",", ":")), quote=False)
    scripts = (
        f'<div id="guide-data" data-assets="{html.escape(assets)}" data-models="{html.escape(models)}" hidden>{data}</div>'
        f'<script src="{html.escape(core)}buildguide.js" defer></script>'
    )
    output = _add_noscript(output)
    hrefs = (re.escape(html.escape(_rel_url(str(path), page.url))) for path in config.extra_css)
    links = (re.search(rf"(?i:<link\b[^>]*\shref\s*=\s*)(?:\"{h}\"|'{h}'|{h}(?=[\s>]))", output) for h in hrefs)
    at = min((m.start() for m in links if m), default=None)
    output = output[:at] + styles + output[at:] if at is not None else output.replace("</head>", styles + "</head>", 1)
    at = output.rfind("</article>") if config.theme.name == "material" else -1
    if at < 0:
        at = output.rfind("</body>")
    return output[:at] + scripts + output[at:]


def on_post_build(config):
    root = Path(config.config_file_path).parent
    archive = _verify_archive(root / "vendor")
    target = (Path(config.site_dir) / "assets" / "buildguide").resolve()
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:gz") as tf:
        for member in tf.getmembers():
            if not member.isfile() or not member.name.startswith(ARCHIVE_PREFIX):
                continue
            rel = member.name.removeprefix(ARCHIVE_PREFIX)
            if not rel or rel in SKIP_ASSETS:
                continue
            dest = (target / rel).resolve()
            if not dest.is_relative_to(target):
                raise ValueError(f"{archive}: unsafe member path {member.name}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is not None:
                dest.write_bytes(src.read())
