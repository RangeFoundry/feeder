"""Build guide data: the BOM checklist carries every BOM row and the configured parts."""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import build
import variants
from feeder import assembly, guide
from feeder.config import CFG
from hooks import buildguide as bg_hook
from hooks import configurator_files

ROOT = Path(__file__).parent.parent
DESIGN = ROOT / "docs" / "design.md"


def test_bom_checklist_has_every_part_once_with_unique_ids():
    printed = [name for name, _ in build.iter_parts()]
    items = guide.bom_items(printed)
    assert len({i["id"] for i in items}) == len(items)
    parts = {i["part"]: i for i in items}
    assert all(parts[name]["group"] == "Printed parts" for name in printed)
    for section, cells in guide.bom_rows():
        if section != "Printed parts":
            item = parts[guide._plain(cells[0])]  # bought parts and fasteners of the BOM file
            if item["group"] != "Fasteners":
                assert item["qty"] == guide._qty(cells[1]), cells[0]


def test_tilt_section_markers_for_the_guide_page():
    text = DESIGN.read_text(encoding="utf-8")
    assert text.index("--8<-- [start:tilt]") < text.index("Tilt choice.") < text.index("--8<-- [end:tilt]")
    assert text.index("Tilt choice.") < text.index("--8<-- [start:tilt-table]") < text.index("| 45 deg |") < text.index("--8<-- [end:tilt-table]") < text.index("--8<-- [end:tilt]")


def test_steps_markdown_numbers_every_assembly_step():
    lines = guide.steps_markdown().splitlines()
    assert lines and all(line.startswith(f"{i}. ") for i, line in enumerate(lines, 1))  # noqa: PT018


def test_steps_detail_markdown_gives_every_step_its_text():
    titles, details = guide.steps_markdown().splitlines(), guide.steps_detail_markdown().splitlines()
    assert len(details) == len(titles)
    assert all(d.startswith(t.replace(". ", ". **", 1) + "**: ") and len(d) > len(t) + 6 for t, d in zip(titles, details, strict=True))


def test_assembly_eyebrow_counts_the_steps():
    assert f">{len(guide.steps_markdown().splitlines())} steps<" in guide.assembly_eyebrow_markdown()


def test_fasteners_table_has_every_fastener_of_the_assembly_in_its_step():
    rows = [line.strip("|").split(" | ") for line in guide.fasteners_markdown().splitlines()[2:]]
    titles = guide.steps_markdown().splitlines()
    counts: dict = {}
    for f in assembly.fasteners_in_body(CFG):
        counts[f.name] = counts.get(f.name, 0) + len(f.at)
    got: dict = {}
    for _, hardware, step in rows:
        n, name = hardware.split(" x ", 1)
        got[name] = got.get(name, 0) + int(n)
        assert step.strip() in titles
    assert got == counts


def test_wiring_board_ends_exist_and_the_motor_runs_through_the_relay():
    board = guide.wiring_board()
    terminals = {f"{k}:{t}" for k, p in board["parts"].items() for side in p["ports"].values() for t in side}
    wires = [c for step in board["steps"] for c in step["connections"]]
    assert len({c["no"] for c in wires}) == len(wires)
    assert all(c["a"] in terminals and c["b"] in terminals and c["color"] in board["colors"] for c in wires)
    ends = {frozenset((c["a"], c["b"])) for c in wires}
    assert {frozenset(("U1:M+", "K1:OUT1")), frozenset(("K1:OUT2", "X1:S1")), frozenset(("X2:S3", "K1:IN"))} <= ends


def test_wiring_has_fuse_series_diode_and_flyback_diode_after_the_relay_contact():
    wires = [c for step in guide.wiring_board()["steps"] for c in step["connections"]]
    ends = {frozenset((c["a"], c["b"])) for c in wires}
    assert {frozenset(("Q1:ON", "F1:1")), frozenset(("F1:2", "D1:A")), frozenset(("D1:K", "XP:1"))} <= ends  # supply side, in series
    assert {frozenset(("D2:K", "K1:OUT2")), frozenset(("K1:OUT2", "X1:S1")), frozenset(("D2:A", "U1:M-")), frozenset(("U1:M-", "X1:S2"))} <= ends  # motor side of the contact


def test_assembly_row_counts_the_assembly_steps():
    assert f": {len(guide.steps_markdown().splitlines())} steps " in guide.assembly_row_markdown()


def test_guide_steps_are_the_viewer_steps():
    steps, used = guide.export._steps(guide.CFG), guide.export.used_steps(guide.assembly.placed(guide.CFG))
    assert len(used) < len(steps)  # the default leaves out the optional drop tube chain
    assert [line.split(". ", 1)[1] for line in guide.steps_markdown().splitlines()] == [steps[s][0] for s in used]


def test_plate_groups_table_has_each_group_of_the_configurator_options():
    rows = guide.plate_groups_markdown().splitlines()[2:]
    assert [r.split(" | ")[0].strip("| ") for r in rows] == [g.replace("_", " ") for g in guide.CFG.calibers.groups]
    assert sum(r.count(",") + 1 for r in rows) == len(guide.CFG.calibers.table)
    assert [r.split(" | ")[2].strip("| ") for r in rows] == ["15 mm ID x 19 mm OD", "16 mm ID x 20 mm OD", "16 mm ID x 20 mm OD", "19 mm ID x 24 mm OD"]


def test_bom_hose_follows_the_plate_set():
    revolver = replace(CFG, case_plate=replace(CFG.case_plate, caliber="revolver"))
    assert "Clear PVC hose 19 mm ID x 24 mm OD" in [i["part"] for i in guide.bom_items([], revolver)]


def test_guide_data_emits_format_version_1_and_validates_against_schema():
    data = guide.guide_data([name for name, _ in build.iter_parts()])
    assert data["formatVersion"] == 1
    assert bg_hook.validate_guide(data, ROOT) == []
    assert not (ROOT / "feeder" / "viewer.html").exists()
    asm = data["assembly"]
    assert [s["title"] for s in asm["steps"]] == [line.split(". ", 1)[1] for line in guide.steps_markdown().splitlines()]
    assert asm["parts"]
    assert asm["fasteners"]
    assert asm["models"]


def test_assembly_view_seats_the_springs_at_the_disc_step_and_leaves_tools_out():
    placed = {p.name: p for p in assembly.placed(CFG)}
    asm = guide.guide_data([name for name, _ in build.iter_parts()])["assembly"]
    step = {p["id"]: p["step"] for p in asm["parts"]}
    springs = [p for p in step if p.startswith("slip_clutch_spring_")]
    assert len(springs) == CFG.clutch.springs_fitted
    assert {step[s] for s in springs} == {step["slip_clutch_disc"]}
    assert not {n for n, p in placed.items() if p.tool} & set(step)
    for seat in assembly.spring_seats(CFG):
        spring = seat * assembly.spring(CFG)
        for host in ("slip_clutch_disc", "slip_clutch_knob"):  # seated in the pockets of both, cutting neither
            other = placed[host].shape
            assert spring.distance_to(other) < 0.01, f"spring at {seat} is off {host}"
            common = spring & other
            assert (common.volume if common.solids() else 0.0) < 1e-3, f"spring at {seat} cuts {host}"


def test_wiring_board_has_wire_gauges_and_diode_bands():
    board = guide.wiring_board()
    assert board["kinds"]["diode"]["band"] is True
    assert board["parts"]["D1"]["kind"] == "diode"
    assert board["parts"]["D2"]["kind"] == "diode"
    assert {"key": "diode", "text": "Silver ring = cathode"} in board["legend"]
    by_no = {c["no"]: c for step in board["steps"] for c in step["connections"]}
    for n in range(1, 8):
        assert by_no[str(n)]["size"] == "0.75 mm²"
    for n in (*range(8, 16), 17):
        assert by_no[str(n)]["size"] == "0.34 mm²"
    assert "size" not in by_no["16"]  # D2 bare cathode lead
    for n in ("21", "22"):
        assert by_no[n]["size"] == "2 x 0.34 mm²"
        assert by_no[n]["cable"] == "Motor cable"


def test_metadata_manifest_matches_options_and_resolves_bom():
    manifest = variants.metadata_manifest()
    assert manifest["options"] == {k: list(v) for k, v in variants.OPTIONS.items()}
    assert manifest["parts"] == {}
    default_choice = {k: v[0] for k, v in variants.OPTIONS.items()}
    for choice in variants.combinations():
        parts, rows = variants.resolve(manifest, choice)
        assert parts == {}
        assert rows
    _, rev_rows = variants.resolve(manifest, {**default_choice, "plate": "revolver"})
    assert any("19 mm ID x 24 mm OD" in r["part"] for r in rev_rows)
    _, gen_rows = variants.resolve(manifest, {**default_choice, "hub": "generic_8mm_flange"})
    assert any("Generic 8 mm aluminium flange coupling" in r["part"] for r in gen_rows)


def test_configurator_hook_uses_metadata_manifest_without_overwriting_full(tmp_path):
    cfg_file = tmp_path / "mkdocs.yml"
    cfg_file.write_text("", encoding="utf-8")
    meta_dir = tmp_path / "build" / "guide"
    meta_dir.mkdir(parents=True)
    (meta_dir / "manifest.json").write_text('{"kind": "metadata"}', encoding="utf-8")
    site = tmp_path / "site"
    cfg = SimpleNamespace(config_file_path=str(cfg_file), site_dir=str(site))

    configurator_files.on_post_build(cfg)
    assert (site / "configurator" / "data" / "manifest.json").read_text(encoding="utf-8") == '{"kind": "metadata"}'

    full_dir = tmp_path / "build" / "configurator"
    full_dir.mkdir(parents=True)
    (full_dir / "manifest.json").write_text('{"kind": "full"}', encoding="utf-8")
    (full_dir / "LICENSE.txt").write_text("license", encoding="utf-8")
    (full_dir / "abc.stl").write_bytes(b"stl")

    configurator_files.on_post_build(cfg)
    assert (site / "configurator" / "data" / "manifest.json").read_text(encoding="utf-8") == '{"kind": "full"}'
    assert (site / "configurator" / "data" / "abc.stl").read_bytes() == b"stl"
