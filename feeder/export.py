"""Assembly exports: one STEP with a labelled part tree (FreeCAD, Fusion), one 3MF with every part placed, and
BuildGuide assembly data with binary STL models."""

import re
from pathlib import Path

from build123d import (
    Color,
    Compound,
    Location,
    Mesher,
    Pos,
    Rot,
    export_step,
    export_stl,
)

from feeder import assembly
from feeder.config import Config
from feeder.parts import layout, mount
from feeder.parts import slip_clutch as sc

EXPLODE_MM = 60.0
COLORS = {  # STEP, 3MF and assembly view colours by kind, RGB 0..1
    "motor": (0.29, 0.32, 0.35), "steel": (0.49, 0.52, 0.55), "body": (0.56, 0.6, 0.59), "wall": (0.56, 0.6, 0.59),
    "extender": (0.56, 0.6, 0.59), "gate": (0.66, 0.55, 0.88), "exit": (0.75, 0.28, 0.45), "alu": (0.77, 0.79, 0.82), "tool": (0.9, 0.77, 0.23), "spring": (0.72, 0.75, 0.77),
    "pla": (0.16, 0.54, 0.49), "ring": (0.48, 0.37, 0.66), "plate": (0.85, 0.79, 0.64), "pla2": (0.75, 0.38, 0.25),
    "pla3": (0.29, 0.37, 0.56), "cap": (0.18, 0.44, 0.62), "drop": (0.25, 0.6, 0.42), "yoke": (0.66, 0.34, 0.29),
    "clamp": (0.36, 0.44, 0.69), "link": (0.79, 0.64, 0.15), "tube": (0.65, 0.68, 0.71), "screw": (0.2, 0.22, 0.24),
    "nut": (0.42, 0.45, 0.48), "washer": (0.62, 0.65, 0.68), "insert": (0.72, 0.58, 0.3), "elec": (0.3, 0.33, 0.38),
    "lid": (0.45, 0.5, 0.56), "panel": (0.12, 0.13, 0.15), "board": (0.1, 0.45, 0.25), "sensor": (0.75, 0.62, 0.2),
}


def _steps(cfg: Config) -> list[tuple[str, str]]:
    """Assembly steps by `Placed.step`, text for the viewer."""
    mt, n = cfg.mount, cfg.clutch.springs_fitted
    split = cfg.body.split
    body_step = {
        "arcs": ("Body core on the motor", "Heat-set inserts into the bottom plane and the skirt first. Countersunk screws from inside the cup, through the floor into the gearbox face."),
        "halves": ("Body halves on the motor", "Heat-set inserts into the bottom plane and the seam posts of half 1 first. Set both halves on the gearbox face, screw them together across each seam post, then the countersunk screws from inside the cup into the gearbox."),
        "one_piece": ("Body on the motor", "Heat-set inserts into the bottom plane first. Countersunk screws from inside the cup, through the floor into the gearbox face."),
    }[split]
    spring_len = sc.spring_working_length(cfg)
    gap_lo, gap_hi = layout.plate_gap_limits(cfg)
    return [
        ("Motor", "Worm gear motor 5840-31ZY with its boss and 8 mm D shaft, drawn as an envelope."),
        body_step,
        ("Wall arcs", f"{cfg.body.wall_segments} arcs, screwed through their key ribs into the core's inserts. Key ribs slot into the skirt grooves, lap joints at the seams."),
        ("Exit insert and gate", "Exit insert from above into its shaft, its ledge in the deck recess: drop opening, funnel and spigot. Gate into the band gap, its ends behind the band ends. To swap the insert: cap, plate and gate off, drop tube twisted off the spigot, lift it out."),
        ("Metal hub with the hub gauge", "Lay the gauge on the cup floor around the shaft, handle away from the set screws. Push the Pololu 2693 hub down onto it, tighten its 2 set screws on the D flat, slide the gauge out by its handle away from the shaft and lift it out."),
        ("Carrier on the hub flange", "Heat-set insert into the carrier top first. Screws into every other hub hole."),
        ("Drive ring and plate gap trial fit", f"Onto the carrier cone. It stays on the clutch when plates change. Trial fit before the disc goes in: drop the case plate onto the ring flange, press it down at the hub and slide feeler gauges from a notch under the plate beside it, at four notches a quarter turn apart. Every reading must be {gap_lo:.2f} to {gap_hi:.2f} mm. If one is outside, the trim is {cfg.track.gap:.2f} less the mean of the four readings. If that would move the lowest reading under {gap_lo:.2f}, the trim is {gap_lo:.2f} less the lowest instead; if it would move the highest over {gap_hi:.2f}, it is {gap_hi:.2f} less the highest. Add the trim to `clutch.gauge_trim`, print the hub gauge again, take ring and carrier off and set the hub again with the new gauge. If the highest and lowest readings differ by more than {gap_hi - gap_lo:.2f} mm, no trim fits them all: see troubleshooting, plate drags on the deck. Lift the plate off."),
        (f"Pressure disc and {n} springs", f"Disc keyed to the carrier hex, bearing on the ring floor inside the ring. Gutekunst VD-127E-01 springs in the disc pockets, free length {cfg.spring.free_length} mm."),
        ("Knob and its screw", f"Tighten once at assembly until the knob sits on the carrier top: springs at {spring_len:.1f} mm, clamp {sc.clamp_force(n, cfg):.1f} N. Plate changes never touch it."),
        ("Case plate", f"{layout.plate_r(cfg) * 2:.1f} mm, {layout.pocket_count(cfg)} notches, closed by the band. Drops over the ring hex onto the flange; lift it by the key ring."),
        ("Cap", f"Twist on by hand until it sits on the plate: about {sc.cap_clamp_force(cfg):.0f} N clamp at 1 Nm (estimate) holds the plate against the brass on the low side. Twist off to change plates."),
        ("Drop tube", f"Inner M18 x 1 lock nut into the slot from the side first. No screw: hold the socket {cfg.drop_tube.twist:.0f} deg counterclockwise (seen from below) of its final position, push it up over the exit spigot until the lugs reach the groove, then turn it clockwise until it stops and drops into the notch, sensor window square. To take it off, lift it out of the notch, turn it back and pull."),
        ("Drop tube chain (optional)", f"Spacer ({cfg.drop_chain.spacer_len:.0f} mm) and angled piece ({cfg.drop_chain.angle:.0f} deg) go on the male end of the part before them the way the drop tube goes on the exit spigot: hold the socket {cfg.drop_tube.twist:.0f} deg counterclockwise (seen from below) of its final position, push it up over the lugs, turn it clockwise until it stops and drops into the notch. They keep the sensor side of the drop tube on +x."),
        ("Hose adapter", "Same bayonet on the last male end. Push the clear hose over its barb and tie the hose to the stand, so its weight does not hang on the bayonet."),
        ("Yoke", "Screws from below into the heat-set inserts in the body's bottom plane."),
        ("Stand tube in its base, clamp on top", f"Screw the floor flange to the bench (or fit the bench clamp), the tube in its socket, set screw tight: it carries the tipping load in the BOM. Leave at least {mt.clamp_h - mt.clamp_wall + cfg.electronics.box_gap + cfg.electronics.box_inner[2] + 2 * cfg.electronics.box_wall:.0f} mm of tube above the base, so the electronics box clears it. Slit clamp: screws on washers in the counterbores, nuts in the pockets. Tongue between the yoke ears on the pivot bolt, a washer on each side, the nylon nut sets the pivot friction."),
        ("Tilt link", f"Pin A in the yoke fork, pin B in the clamp fork, a washer on each side and a nylon nut each. Adjustable link: fixed rod end on a captive M6 nut and a jam nut, adjust end between two nuts on a {mount.rod_length(cfg):.0f} mm M6 threaded rod, {mt.tilt_range[0]:.0f} to {mt.tilt_range[1]:.0f} deg. Or one printed fixed link per angle ({', '.join(f'{t:.0f}' for t in mt.fixed_tilts)} deg) on the same pins."),
        ("Wall extender (optional)", f"One open arc of {cfg.body.extender_arc:.0f} deg over the low side, {cfg.body.extender_h:.0f} mm more wall leaning {cfg.body.extender_lean:.0f} deg toward the bowl axis, top at the wall slant. The sleeve slides {cfg.body.extender_lap:.0f} mm down over the outside of the wall top. A nut into each rib pocket first, then countersunk screws from inside the bowl through wall and sleeve into the rib nuts. The high side stays open."),
        ("Electronics box", f"Heat-set inserts into the corner posts and the relay standoffs first. The box clamps the stand tube {cfg.electronics.box_gap:.0f} mm below the tilt clamp, beside it with its front toward the user: right or left of the tube, the left box is the mirror image. Screws on washers in the counterbores from the outside, nuts in the pockets from the gap at the wall. Timer relay module onto its standoffs, screws into the inserts. GX12 sockets into the side face, each with its panel nut inside. Fuse holder into its cradle on the back wall and the two splice connectors into theirs, a cable tie through the tunnel under each. Tie the wires of each socket to the pad behind it and leave a loop of about {cfg.electronics.service_loop:.0f} mm free behind the socket."),
        ("Lid with the controls", "PWM knob, toggle switch and DC jack into the lid from the front, each with its panel nut on the inside. The text engraved in the lid is the pin map of the plugs and the polarity of the jack. The PWM controller hangs on the back of the knob potentiometer. Lid on the box, screws from the front. The cables are long enough to open it."),
        ("Level sensor", "Sensor from the outside through the plate hole and the inner lock nut until its face touches the window wall, outer lock nut on the plate. Plug it into the GX12 3-pin socket."),
    ]


def used_steps(placed: list) -> list[int]:
    """The `Placed.step` values that have parts, in order: the viewer shows only these, renumbered."""
    return sorted({p.step for p in placed})


def _matrix(loc) -> list[float]:
    """Location as a column-major 4x4 matrix (three.js Matrix4.fromArray)."""
    t = loc.wrapped.Transformation()
    rows = [[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)] + [[0.0, 0.0, 0.0, 1.0]]
    return [round(rows[r][c], 5) for c in range(4) for r in range(4)]


def _hex_color(kind: str) -> str:
    r, g, b = COLORS[kind]
    return f"#{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}"


def _tilt_frame(tilt: float, cfg: Config) -> Location:
    """Rigid transform from the body frame into the mounted frame (stand tube vertical, Z up)."""
    py, pz = mount.pivot_point(cfg)
    return Pos(0, py, pz) * Rot(X=tilt) * Pos(0, -py, -pz)


def _step_ids(titles: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    out: list[str] = []
    for title in titles:
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "step"
        seen[slug] = seen.get(slug, 0) + 1
        out.append(slug if seen[slug] == 1 else f"{slug}-{seen[slug]}")
    return out


def assembly_data(cfg: Config, models_dir: Path | None = None, model_prefix: str = "models/") -> dict:
    """Assembly section for BuildGuide formatVersion 1; writes binary STLs to `models_dir` when given."""
    tilt = assembly.body_tilt(cfg)
    # BuildGuide keeps a part in view from its step on and cannot take one out, so a tool (the hub gauge) is left out:
    # its step text says how to use it and take it out
    placed = [p for p in assembly.placed(cfg, tilt) if not p.tool]
    fs = assembly.fasteners_in_body(cfg, tilt)
    frame, rot = _tilt_frame(tilt, cfg), Rot(X=tilt)
    steps_all = _steps(cfg)
    used = used_steps(placed)
    step_ids = _step_ids([steps_all[s][0] for s in used])
    step_id_of = dict(zip(used, step_ids, strict=True))
    models: dict[str, str] = {}
    parts: list[dict] = []
    fasteners: list[dict] = []
    if models_dir is not None:
        models_dir.mkdir(parents=True, exist_ok=True)
    for p in placed:
        models[p.name] = f"{model_prefix}{p.name}.stl"
        if models_dir is not None:
            export_stl(frame * p.shape, str(models_dir / f"{p.name}.stl"), tolerance=0.05, angular_tolerance=0.3)
        v = (rot * Pos(*p.explode)).position
        parts.append({
            "id": p.name,
            "title": p.name.replace("_", " "),
            "model": p.name,
            "color": _hex_color(p.kind),
            "step": step_id_of[p.step],
            "explode": [round(v.X * EXPLODE_MM, 2), round(v.Y * EXPLODE_MM, 2), round(v.Z * EXPLODE_MM, 2)],
        })
    # The springs share one model, placed by matrix and drawn coarser: at the parts' tolerance a helix is 1 MB of STL
    models["slip_clutch_spring"] = f"{model_prefix}slip_clutch_spring.stl"
    if models_dir is not None:
        export_stl(assembly.spring(cfg), str(models_dir / "slip_clutch_spring.stl"), tolerance=0.1, angular_tolerance=0.6)
    disc_step, up = step_id_of[next(p.step for p in placed if p.name == "slip_clutch_disc")], (rot * Pos(0, 0, EXPLODE_MM)).position
    parts += [{
        "id": f"slip_clutch_spring_{i}",
        "title": f"slip clutch spring {i}",
        "model": "slip_clutch_spring",
        "color": _hex_color("spring"),
        "step": disc_step,
        "matrix": _matrix(frame * seat),
        "explode": [round(up.X, 2), round(up.Y, 2), round(up.Z, 2)],
    } for i, seat in enumerate(assembly.spring_seats(cfg))]
    for i, f in enumerate(fs):
        key = f"fastener_{i}"
        models[key] = f"{model_prefix}{key}.stl"
        if models_dir is not None:
            export_stl(f.shape, str(models_dir / f"{key}.stl"), tolerance=0.05, angular_tolerance=0.3)
        fasteners.append({
            "model": key,
            "kind": f.name,
            "host": f.host,
            "order": f.seq,
            "explode": round(f.shape.bounding_box().size.Z + 10, 1),
            "instances": [_matrix(frame * loc) for loc in f.at],
        })
    return {
        "note": f"Body {cfg.body.split.replace('_', ' ')}, default configuration, mounted at {tilt:g} deg. Drag or use the arrow keys to turn the view.",
        "models": models,
        "parts": parts,
        "fasteners": fasteners,
        "steps": [{"id": sid, "title": steps_all[s][0], "text": steps_all[s][1]} for s, sid in zip(used, step_ids, strict=True)],
        "views": [
            {"title": "Front", "azimuth": 30, "elevation": 20},
            {"title": "Side", "azimuth": 0, "elevation": 10},
            {"title": "Top", "azimuth": -90, "elevation": 85},
        ],
    }


def export_assembly(cfg: Config, out: Path, title: str) -> list[Path]:
    """Write feeder.step and feeder.3mf for `cfg` to `out`."""
    out.mkdir(parents=True, exist_ok=True)
    tilt = assembly.body_tilt(cfg)
    placed, fs = assembly.placed(cfg, tilt), assembly.fasteners_in_body(cfg, tilt)
    solids = []
    for p in placed:
        if not p.tool:
            p.shape.label, p.shape.color = p.name, Color(*COLORS[p.kind])
            solids.append(p.shape)
    for f in fs:
        for loc in f.at:
            s = loc * f.shape
            s.label, s.color = f.name, Color(*COLORS[f.kind])
            solids.append(s)
    export_step(Compound(label=title, children=solids), out / "feeder.step")
    mesher = Mesher()
    for s in solids:
        mesher.add_shape(s, linear_deflection=0.05, angular_deflection=0.3, part_number=s.label)
    mesher.write(out / "feeder.3mf")
    return [out / "feeder.step", out / "feeder.3mf"]
