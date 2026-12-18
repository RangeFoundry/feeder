"""Built-site accessibility (WCAG 2.2 AA via Playwright + axe-core) and interactive page checks.

Skips cleanly when `site/build/` has not been built yet so unit-only `pytest` runs without the site.
Run after `build.py --no-test --guide` and `pnpm build` in `site/`.
"""

import functools
import http.server
import importlib
import json
import os
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SITE = ROOT / "site" / "build"
# axe-core is a devDependency of the site (site/package.json)
AXE_JS = ROOT / "site" / "node_modules" / "axe-core" / "axe.min.js"
WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
SITE_PREFIX = json.loads((ROOT / "site" / "site.json").read_text(encoding="utf-8"))["baseUrl"].rstrip("/")
# the pages with a BuildGuide component: it renders after its data has loaded
COMPONENT_PAGES = {"bom/", "assembly/", "wiring/"}
REQUIRE_A11Y = bool(os.environ.get("REQUIRE_SITE_A11Y"))


def _site_pages() -> list[str]:
    if not (SITE / "index.html").is_file():
        return []
    pages = []
    for html_file in sorted(SITE.rglob("*.html")):
        rel = html_file.relative_to(SITE).as_posix()
        if rel.startswith("generated/"):
            continue
        if rel == "index.html":
            pages.append("")
        elif rel.endswith("/index.html"):
            pages.append(rel.removesuffix("index.html"))
        else:
            pages.append(rel)
    return pages


class _SiteHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        if SITE_PREFIX and (path == SITE_PREFIX or path.startswith(f"{SITE_PREFIX}/")):
            path = path.removeprefix(SITE_PREFIX) or "/"
        return super().translate_path(path)

    def log_message(self, format: str, *args: object) -> None:
        pass


@pytest.fixture(scope="module")
def site_url():
    if not (SITE / "index.html").is_file():
        msg = "site/build/ not built; run `build.py --no-test --guide` and `pnpm build` in site/ first"
        if REQUIRE_A11Y:
            pytest.fail(msg)
        pytest.skip(msg)
    handler = functools.partial(_SiteHandler, directory=str(SITE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}{SITE_PREFIX}/"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="module")
def browser(site_url):
    sync_playwright = (
        importlib.import_module("playwright.sync_api").sync_playwright
        if REQUIRE_A11Y
        else pytest.importorskip("playwright.sync_api").sync_playwright
    )
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            yield b
        finally:
            b.close()


def _wait_settled(page, rel_path: str) -> None:
    page.wait_for_load_state("networkidle")
    if rel_path == "configurator/":
        page.wait_for_selector("#configurator-bom tr", timeout=10_000)
    elif rel_path in COMPONENT_PAGES:
        page.wait_for_selector(".ag-guide", timeout=15_000)


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1440])
def test_built_site_passes_axe_wcag22_aa(browser, site_url, scheme, width):
    pages = _site_pages()
    assert pages, "no built pages found under site/build/"
    context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme)
    page = context.new_page()
    violations: list[str] = []
    try:
        for rel in pages:
            page.goto(f"{site_url}{rel}", wait_until="domcontentloaded")
            _wait_settled(page, rel)
            page.add_script_tag(path=str(AXE_JS))
            result = page.evaluate(
                "(tags) => axe.run({ runOnly: { type: 'tag', values: tags } })",
                WCAG_TAGS,
            )
            for v in result["violations"]:
                for node in v["nodes"]:
                    target = " ".join(node["target"])
                    summary = (node.get("failureSummary") or "").splitlines()[-1] if node.get("failureSummary") else ""
                    violations.append(f"{rel or 'index.html'} [{scheme} {width}px] {v['id']}: {target}: {summary}")
    finally:
        context.close()
    assert violations == [], "\n".join(violations)


def test_configurator_selects_stay_interactive_and_update_bom(browser, site_url):
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    try:
        page.goto(f"{site_url}configurator/", wait_until="domcontentloaded")
        _wait_settled(page, "configurator/")
        assert not page.locator("#configurator-form fieldset").is_disabled()
        for select in page.locator("#configurator-form select").all():
            assert select.is_enabled()
        assert page.locator("#configurator-bom tr").count() > 0
        page.select_option("select[name='plate']", "revolver")
        assert "19 mm ID x 24 mm OD" in page.locator("#configurator-bom").inner_text()
        page.select_option("select[name='hub']", "generic_8mm_flange")
        assert "Generic 8 mm aluminium flange coupling" in page.locator("#configurator-bom").inner_text()
    finally:
        context.close()


def test_assembly_page_mounts_buildguide_assembly_without_viewer_iframe(browser, site_url):
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    try:
        page.goto(f"{site_url}assembly/", wait_until="domcontentloaded")
        _wait_settled(page, "assembly/")
        assert page.locator("iframe[src*='viewer.html']").count() == 0
        assert page.locator(".ag-guide .ag-assembly").count() == 1
        assert page.locator(".ag-guide .ag-asm-go").count() > 0
    finally:
        context.close()
