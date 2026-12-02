# Design reference

What each option in `feeder/config.py` controls, what every printed part does and which hardware it takes, and the reasons behind the plate sets, the drop tube and the tilt mount. Build and simulation commands are in [development.md](development.md).

## Configuration

All dimensions and options are in `feeder/config.py` (frozen dataclasses, instance `CFG`). Fastener head sizes, nominal lengths and ISO 273 clearances come from bd_warehouse.

| Section | Contents |
|---|---|
| `print` | sliding fit gap, minimum wall, longest bridge, PLA density and fill (for the mount balance) |
| `fasteners` | heat-set insert holes (CNC Kitchen), thread pitches, head fit, minimum thread engagement |
| `printer` | bed size and edge margin. The plate and band diameter follow from the bed |
| `calibers` | rim diameter, minimum rim thickness and case length per caliber (C.I.P. TDCC) |
| `motor` | 5840-31ZY output shaft, boss, mounting screws, gearbox and can envelope, direction of the can, mass range |
| `case_plate` | caliber or caliber group, notches or holes, pocket clearance and pitch, plate height over case length, chamfers, pickup channels, ribs or ridges (`ribs`), pull eye, design fill, item and orientation (`item`, `orient`) with the tilt of each (`tilts`), rotation direction (below), drag estimate |
| `body` | split (`arcs`, `halves`, `one_piece`), floor, wall height, deck, cup, ribs, skirt, wall joint screws and keys, seam post screws, wall extender, motor can tunnel |
| `track` | gap from plate to deck, band ring, gate setback, chamfer and lap |
| `exit` | drop opening length over case length, funnel lean and length, bore clearance, spigot, ledge in the deck recess |
| `plate_seat` | interface of every collator plate: hex drive, plate thickness at the hub, lead-in, cap recess gap, tallest plate |
| `drive_ring` | wear ring on the clutch cone: cone, floor, flange, disc gap, cap thread (3 starts, 45 deg flanks) |
| `cap` | twist cap: diameter, top, knob gap, grips, hand torque and friction estimates |
| `spring` | clutch spring (Gutekunst VD-127E-01) |
| `metal_hub` | Pololu 2693 aluminium hub (default) or `GENERIC_8MM_FLANGE`, an 8 mm flange coupling with nuts under the flange (unverified) |
| `electronics` | electronics box: gap below the clamp, inner size, wall, clamp, lid screws, relay holes and standoffs, panel hole sizes, envelopes of the panel parts and modules (unverified) |
| `clutch` | slip clutch geometry, height gauge, screws, friction and torque limits |
| `drop_tube` | bayonet (lug size, twist, notch lift), M18x1 sensor (length, thread), lock nut and window sizes, hose sizes and barb |
| `drop_chain` | optional chain parts (`parts`), spacer length, bend angle and leg length of the angled piece |
| `mount` | tilt mount: body inserts, tube (round or square, 25 mm), tilt range 40 to 60 deg, M10 pivot, tilt link pins and rod, fixed link angles, body mass and load limits, unmodelled mass |
| `sim` | simulation of brass on the plate: case mass, centre of mass height, solver step and iterations, plate collider thresholds, warm-up turns, box segments round the bowl ([Simulation](development.md#simulation)) |

Rotation direction (`case_plate.direction`): the thread hand of the drive ring and the cap follows it (`slip_clutch.thread_hand`), and so does the wiper arm on the body when `track.wiper_h` is above 0. The wiring has one motor polarity, so set it here and print the drive ring and the cap, and the body with a wiper, as a matching set: a cap of one hand does not engage a drive ring of the other. A motor that turns the wrong way at the first power-up gets its two cores swapped at the motor terminals, never at the controller, the relay or the plugs.

## Parts

Full hardware list for the default 9mm case feeder: [`bom/case_feeder_9mm.md`](../bom/case_feeder_9mm.md). The parts of the tilt mount are under [Tilt mount](#tilt-mount).

### Clutch and cap

| Part | Hardware |
|---|---|
| `slip_clutch_carrier_metal_hub` | Pololu 2693 hub with its 2 M3 set screws, 3 x ISO 4762 M3 x 10, CNC Kitchen M5 x 9.5 insert. `GENERIC_8MM_FLANGE`: 2 x ISO 4762 M3 x 12 with ISO 4032 M3 nuts |
| `slip_clutch_hub_gauge` | none |
| `slip_clutch_drive_ring` | none |
| `slip_clutch_cap` | none |
| `slip_clutch_disc` | 6 Gutekunst VD-127E-01 springs |
| `slip_clutch_knob` | ISO 4017 M5 x 16 |

- **Hub gauge.** A fork as thick as the floor gap under the hub boss (plus `clutch.gauge_trim` from the plate gap trial fit), with a handle up past the deck. Lay it on the cup floor around the shaft, push the hub down onto it, tighten the hub set screws, slide it out by the handle (away from the shaft, about 21 mm) and lift it out. The plate then sits at its design height above the track. Prints fork down.
- **Drive ring.** Sits on the clutch cone with disc, springs and knob inside and stays there when plates are changed. Reprint it when the cone or floor wears. Prints flange down.
- **Cap.** Twists onto the ring thread by hand (right-hand for the default counter-clockwise plate) and clamps the plate. Prints top down.
- **Knob.** Its screw is tightened once at assembly, until the knob sits on the clutch. The spring length, and with it the slip torque, then never changes.

Slip torque with 6 springs: 0.84 to 2.10 Nm (estimate). The controller has no current limit and the motor's stall torque is far above the gearbox limit of 3.92 Nm, so the clutch is the only torque limit for the gearbox. Plate drag under 250 cases: 0.24 Nm at 45 deg, 0.27 Nm at 38 deg (estimate, `layout.plate_drag_torque`).

Plate change, no tools: twist the cap off, lift the plate off the ring hex, drop the next plate on, twist the cap on firmly by hand. It holds the plate down against the brass on the low side (`slip_clutch.cap_clamp_force`).

Cap hold on a reverse. The thread hand follows `case_plate.direction`, so brass drag tightens the cap. A plate turned the other way (a short unjam move, a motor wired the other way) drags it toward loosening, held by thread friction alone:

- At the hand-tight clamp, 250 cases (1 kg) and the flattest tilt (38 deg) the cap holds 0.16 Nm against at most 0.10 Nm of drag: margin 1.59 against the required 1.25, on every plate set (estimates, `slip_clutch.cap_holding_torque`, `layout.cap_drag_torque`, `cap.mu_low`).
- The margin is static, so the length of a reverse does not matter, the fill does: it is gone at 1.27 kg of brass at that tilt.
- Twist the cap on firmly by hand before a reverse, and do not fill beyond 1 kg of brass.
- No positive lock is fitted: it would add a part for a case that does not occur within the limits.

### Case plate

| Part | Hardware |
|---|---|
| `case_plate_9mm_luger` | 25 mm split key ring |

- **Size.** 240.2 mm, 34 notches open to the rim, 7.09 mm high on a 256 mm bed.
- **Pockets.** The band closes each notch, so the pocket is rim + 3 mm measured to the band. `case_plate.notches` False: closed round holes for an A/B test.
- **Pickup channels.** A shallow channel (1.5 mm deep at the pocket, 25 mm long) leads into each pocket.
- **Ribs.** 6 half-round radial ribs stir the pile (`case_plate.ribs` `per_pocket`: a ridge between every two pockets instead).
- **Seat.** Drops over the ring hex onto its flange, 6 mm thick at the hub, cap recess above. The ring in the eye beside the cap lifts the plate.

### Body

| Part | Hardware |
|---|---|
| `body_core` | 4 x ISO 10642 M4 x 10 (motor, from inside the cup), 9 x CNC Kitchen M3 x 5.7 inserts (wall joints), 4 x CNC Kitchen M5 x 9.5 inserts (mount) |
| `body_wall_0` to `body_wall_2` | 3 x ISO 4762 M3 x 12 each, into the core inserts |
| `body_extender` (optional) | 4 x ISO 10642 M3 x 12, 4 x ISO 4032 M3 nuts |
| `body_track_gate` | none |
| `body_exit_insert` | none |
| `body_exit_insert_blank` (optional) | none |

**Core.** Prints bottom down.

- Deck and band in one piece: the band is a C ring on the deck round the plate, 3.5 mm thick, up to the longest case plus 3.5 mm above the deck. It closes the plate notches, so cases slide on it and on the deck, never on the wall seams. Its gap over the exit takes the gate.
- Optional wiper (`track.wiper_h`, 0 for none): a fixed arm on the band just before the exit, `track.wiper_reach` over the plate, its underside `wiper_h` above an upright case of the plate set (`case_plate.caliber`), so a case standing on a pocket or stacked above one is knocked back. It needs a core printed for that plate set. The arm is over the plate rim, so lift the plate out on the side away from it first. Unverified, not tried on hardware.

**Walls.** Lap joints at the seams, key ribs in the core skirt.

- The wall top is full height (125 mm above the plate bottom, `body.wall_h`) on the low side and falls at 15 deg toward the high side (`body.wall_slant`: the flattest tilt, 40 deg, less `body.heap_angle`, 25 deg), not below 45 mm above the plate top (`body.wall_low`, about two 9mm cases and more than the longest case of any plate set).
- Brass lies level in the world, so at 40 deg tilt the level line falls at 40 deg and the wall top stays 25 deg above it for a heap or a case the plate throws up.
- Wall above the plate top for the 9mm plate: 118 mm on the low side, 84 mm in the centre, 51 mm at the high end and in the exit sector. The floor is 49 mm above the 9mm plate top, because one wall serves every plate set and the revolver plate sits highest.

**Extender.** 60 mm more wall (`body.extender_h`, 0 for none) over a 200 deg arc centred on the low side (`body.extender_arc`, the widest the 250 mm bed takes on its slanted top, the exit sector stays open).

- Above the full wall top it leans 25 deg toward the bowl axis (`body.extender_lean`, 20 to 30 deg), so its top edge sits 28 mm inside the wall and a case thrown up falls back in. Flat top at the wall slant.
- The sleeve slides 15 mm down over the outside of the wall top. The screws go in from inside the bowl, head flush in the wall, through wall and sleeve into the nuts captive in ribs outside the sleeve.
- Prints on its flat top, turned on the bed to fit, without support.

**Track gate.** Band sector in the band gap, on the exit insert. Prints top down.

- Its face is 0.5 mm behind the band face, and the band ends have a 1 mm 45 deg lead-in, so cases pass the seams in either direction.
- The band ends lap 6 mm behind its ends, so it lifts out but cannot move inward.

**Exit insert.** Wear part: drop opening, funnel (30 deg lean toward the bowl centre) and spigot with the 2 bayonet lugs of the drop tube, in a block that fills a vertical shaft through the core, so it drops in from above. Its 3 mm ledge rests in a 2 mm deck recess round the shaft, the gate and the plate keep it down. Prints top down.

**Exit insert blank.** Closes the exit: the insert's block and ledge with no opening, funnel or spigot (for a second exit position, if one is ever added, not in the default assembly). Prints top down.

Body splits (`body.split`), each fits a 256 mm bed:

| Split | Parts | Plate | Joint |
|---|---|---|---|
| `arcs` (default) | `body_core` and 3 `body_wall_*` | 240.2 mm, 34 pockets | 9 x M3 x 12 into core inserts, lap joints |
| `halves` | `body_half_0`, `body_half_1` | 240.2 mm, 34 pockets | per seam a post outside the wall with 3 x M3 x 12 into CNC Kitchen M3 x 5.7 inserts (6 of each) |
| `one_piece` | `body` | 233.0 mm, 33 pockets | none |

- `halves`: cut through the shaft at 35 deg (`body.halves_seam`), clear of the exit, the motor screws, the mount inserts and the motor can tunnel. 3 motor screws hold half 0 and 1 holds half 1 to the gearbox. Each half prints across the bed diagonal. The motor and the clutch stay concentric only as well as the halves are screwed together: tighten the post screws with both halves flat on a table.
- `one_piece`: plates, gate and exit insert follow the bowl, so this body needs its own.

### Drop tube and chain

| Part | Hardware |
|---|---|
| `drop_tube` | M18x1 inductive sensor (LJ18A3-8-Z/AX default) with 2 M18x1 lock nuts (24 AF x 4, unverified, measure on delivery) |
| `drop_hose_adapter` | none |
| `drop_spacer` (optional) | none |
| `drop_angled` (optional) | none |

- **Drop tube.** Bayonet socket over the exit spigot, no screw ([Drop tube attachment](#drop-tube-attachment)). Window, nut slot and plate for the sensor; the assembly draws the sensor (65 mm, unverified) between its lock nuts. The lower end is the exit spigot's form (male, `drop_tube.male`): the next part chains on it. The bore only steps outward along the path. No spring outlet. Prints socket down, no supports (brim advised).
- **Hose adapter.** Ends the chain: the same socket and bayonet as the drop tube, barb for the plate set's clear PVC hose (`drop_tube.hose`, [Plate sets](#plate-sets)), the tube bore through it. Prints socket down, no supports.
- **Spacer.** Socket, 30 mm of straight tube (`drop_chain.spacer_len`) and the male form, the bore of the drop tube.
- **Angled piece.** Socket, a 30 deg bend sideways to the lugs, away from the body (`drop_chain.angle`), 25 mm legs (`drop_chain.leg_len`) and the male form. Prints socket down, the lugs still print without supports at the bend.

### Electronics box

| Part | Hardware |
|---|---|
| `electronics_box` or `electronics_box_left` | tube clamp: 2 x ISO 4762 M5 x 35 on ISO 7089 washers into ISO 4032 nuts |
| `electronics_lid` | 4 x ISO 4762 M3 x 8 into CNC Kitchen M3 x 5.7 inserts in the corner posts |

Upright box beside the stand tube, 10 mm below the tilt clamp, its front with the controls toward the user and clear of the drop path: right of the tube, or left as the mirror image. 96 x 54 x 120 mm inside (wide x deep x tall), 1.5 mm chamfer on the outside edges of box and lid. The box prints on its back wall, the lid flat.

- **Clamp.** Its own slit clamp holds the tube and stands off the side wall, joined to it by a web in front of the screws.
- **Back wall.** The DROK timer relay module (71 x 39 mm board, 25 mm high with its LCD and terminals, `electronics.relay_board`) sits on 4 standoffs, 64 x 32 mm hole spacing (`electronics.relay_holes`, an estimate, unverified: measure on delivery). Above the relay, a cradle for the fuse holder and two for the splice connectors, open toward the lid, each with a cable-tie tunnel (3.5 x 1.5 mm) under it.
- **Lid.** PWM knob, toggle switch and DC jack in a column. The PWM controller hangs on its knob potentiometer nut (7.2 mm hole, unverified, the pot must be on the board or on a lead). The lid comes off forward.
- **Side face.** GX12 motor (2-pin) and sensor (3-pin) sockets one above the other, 19.5 and 45 mm above the box floor (`electronics.socket_z`), in the front band between the relay and the lid, because their bodies and solder cups reach 30 mm into the box (unverified). They clear the relay and the DC jack. Each has a free run of 30 mm behind it for a service loop (`electronics.service_loop`) and a tie pad on the wall for its wires.
- **Pin map.** Engraved in the lid's outer face: right of the column SPEED, POWER and 12V IN with TIP +, left of it SENSOR 1 BN, 2 BU, 3 BK and MOTOR 1 +, 2 -. The pins and the polarity come from the wiring data (`feeder/wiring.py`), so the lid and the wiring page cannot disagree.
- **Holes.** Sizes are in `electronics.front_holes` and `electronics.side_holes`. Panel hole sizes and relay hole spacing are seller values, unverified.
- **Assembly model.** Shows the bought electronics as envelopes with their nuts, no wires: M18 sensor with 2 lock nuts, relay and PWM controller modules, switch, jack, knob and both GX12 sockets with a panel nut each. Their sizes are seller values, unverified.

## Plate sets

One body and band take every plate: the exit shaft in the core holds any set's exit insert, the wall and band suit the longest case.

- A change to another caliber group swaps the plate, exit insert and drop tube (`build.py --plates`). No tools: twist the cap off, lift the plate and the gate out, twist the drop tube off the spigot, lift the insert out.
- Set `case_plate.caliber` to a group or to one case of `calibers.table` (C.I.P. sheet values, rimmed rim thickness from SAAMI).
- The exit opening is not adjustable: each plate set has its own exit insert, a slide would add a part and a lock for no gain.

Every set delivers cases base down (`case_plate.item` `case`, `case_plate.orient` `base_down`). Lengths in mm, tilt in deg:

| Set (`case_plate.caliber`) | Cases | Plate height | Pocket | Pockets | Start tilt | 45 deg capacity | Drop bore | Hose ID x OD |
|---|---|---|---|---|---|---|---|---|
| `9mm_luger` (default, one case) | 9mm Luger | 7.09 | 12.96 | 34 | 45 | 406 | 10.56 | 15 x 19 |
| `pocket_pistol` | .25 ACP, .32 ACP, .380 ACP | 6.06 | 12.53 | 36 | 45 | 499 | 10.13 | 15 x 19 |
| `small_pistol` | 9mm Makarov, 9mm Luger, .45 GAP, 9x21 | 7.22 | 14.94 | 29 | 50 | 255 | 12.54 | 16 x 20 |
| `large_pistol` | .40 S&W, .357 SIG, .45 ACP, .38 Super, 7.62x25, 10mm Auto | 8.60 | 15.19 | 29 | 50 | 200 | 12.79 | 16 x 20 |
| `revolver` | .38 Special, .357 Magnum, .44 Special, .44 Magnum, .45 Colt | 11.46 | 16.06 | 27 | 45 | 127 | 13.66 | 19 x 24 |

- **Capacity** is the room in the bowl, not the fill: fill at most 1 kg of brass on any plate set (about 250 9mm cases), because the clutch, cap and mount checks assume no more. It counts the group's largest case.
- **Group or one-case plate.** A group plate gives its smallest case up to 2.3 mm more play than a one-case plate, so more cases may go in upside down (untested). A one-case plate (any key of `calibers.table`) is the tight option.
- **Not built.** Rifle cases and bullets need another exit.
- **Hose.** Each set takes the smallest size of `drop_tube.hoses` (clear PVC, Tricoflex Cristal range) whose inner diameter is at least the largest rim plus 2 mm (`hose_play`) and under the diagonal of every case, so no case turns over in it, and whose barb keeps `print.min_wall` round the tube bore. A set with no such size raises an error.
- **Item and orientation.** What a set delivers is `case_plate.item` (`case`, later `bullet`) and `case_plate.orient` (`base_down`: mouth up at the exit). The plate, the exit insert and the tilt preset are selected from them, and only the pairs in `case_plate.tilts` are built (`case`/`base_down`, start tilt 45 deg or steeper): any other pair raises an error that names them. Orientation stays a property of the pocket and ridge geometry and the tilt, there is no flip module.

### Start tilt

The start tilt (`layout.tilt`) is the flattest fixed link angle, from the 45 deg preset of the item and orientation up, at which a mouth-down case of every caliber of the set tips out of its pocket at the high side and falls back.

Statics only (`layout.tip_tilt`): an upright case on the deck leans on the top edge of the inner pocket wall, which the pickup channel lowers by about 1.1 mm. The centre of mass is taken at 0.39 of the case length from the base, the high end of the estimate (`case_plate.com_range`, 0.33 to 0.39). Wide short cases need the most tilt:

| Plate | Case | Tips out above (deg), at 0.39 | at 0.36 | Start tilt (deg) |
|---|---|---|---|---|
| `small_pistol` | .45 GAP | 49.2 | 46.1 | 50 |
| `large_pistol` | .40 S&W | 46.2 | 42.8 | 50 |
| `9mm_luger` | 9mm Luger | 43.4 | 40.5 | 45 |

Of the one-case plates, `45_gap` (48.8 deg) and `45_acp` (45.1 deg) start at 50 deg, every other one at 45. At 50 deg the wall alone holds 204 cases on `small_pistol` and 160 on `large_pistol`. Estimate: the simulation and the bench decide.

## Drop tube attachment

The drop tube twists onto the exit spigot, no screw and no tool (`drop_tube`, `exit.spigot_len`). Two lugs on the spigot (wide on the sensor side, narrow opposite) enter slots from the socket mouth, turn 60 deg along a groove and drop 1 mm into a notch at the stop.

- To fit: hold the socket 60 deg counterclockwise (seen from below) of its final position, push it up over the spigot until the lugs reach the groove, turn it clockwise until it stops and drops into the notch.
- Hose pull and vibration: the tube hangs on the notch floors, so its weight and an axial hose pull load the lugs against a 45 deg floor, the strong direction. Sideways hose pull is carried by the spigot over the full socket depth. To turn the tube off, lift it 1 mm (`lock_lift`) out of the notch first, which a shaking or pulled hose does not do on its own. Strength and hold are estimates until a print is tried.
- Sensor window: the stop at the end of the 60 deg turn fixes the tube's azimuth, with the lug-to-notch fit (`print.fit`) as the only play, at most 0.3 mm at the window (checked in `tests/test_drop_tube.py`). The wide and the narrow lug make the tube fit one way only, sensor on the +x side of the body.

## Drop tube chain

Parts chain on the drop tube instead of more openings in the bowl: one drop opening is active, and what differs between presses and uses lies below the spigot.

- Every part of the chain (`drop_chain`) has the drop tube's socket and bayonet at its mouth. The drop tube, the spacer and the angled piece end in the exit spigot's male form (same lugs and outline), so the spacer and the angled piece chain in any order. The hose adapter ends the chain with the barb.
- `drop_chain.parts` lists the optional parts between the drop tube and the hose adapter, in order: `()` is the default assembly, `("spacer", "angled")` puts both in the assembly. An unknown name raises an error that names the supported ones.
- Bore: every part keeps the drop tube bore (`test_drop_chain`), so it never narrows along the path. A part with another bore, or an offset piece, takes the same two forms.
- Sensor window: the wide lug and the stop carry +x through the chain, the drop tube stays the first tube and the sensor is not in the way (`test_drop_chain`).
- Fit: each part hangs on the notch floors of the part before it, turn on and off as in [Drop tube attachment](#drop-tube-attachment).
- Press adapters attach at the end of this chain.

## Hose and sensor

- Lay the hose downhill all the way to the press, with no loops or rising sections, and tie it to the stand: the bayonet lugs are 1.2 mm high and carry the drop tube, the sensor and the hose. A 9mm case (21.6 mm diagonal) cannot turn over in the 15 mm hose or the 10.9 mm bore.
- The sensor sees the case through the 1.0 mm `drop_tube.window_t` wall. With a brass correction factor of 0.3 to 0.5 the LJ18A3-8 switches at 1.9 to 3.2 mm (estimate). A case lies 1.45 to 1.90 mm from the sensor face. Test with real cases before printing more. If it misses cases, set `window_t` to 0.6 or use a longer-range M18 sensor.
- Each falling case passes the sensor in about 0.1 s. Use an off-delay timer relay (BOM) so the motor stops only on a full tube, not on each case. Start with an OP of 0.5 s: longer than one passing case, shorter than the free drop path above the sensor takes to fill at the case rate. The sensor sits 76.2 mm below the deck for every plate set, 4.0 case lengths of 9mm, and the 9mm plate passes up to 3.7 pockets per second at 6.5 rpm, so a 2 s delay lets cases stand in the funnel and jam under the plate.

## Tilt mount

Yoke on the 4 M5 inserts of the body core, M10 pivot axis parallel to x, tube clamp on a vertical 25 mm tube (`mount.tube_shape` round or square). A tilt link joins a fork under the yoke (pin A) and a fork on the low side of the clamp block (pin B).

- The weight keeps the link in compression at every tilt, empty or full (`test_mount`, centre of mass from the CAD volumes).
- The nylon nut on the pivot bolt sets the pivot friction.
- `test_mount` also checks a 50 N push anywhere on the rim (`mount.push`) against the printed layer strength.

| Part | Hardware |
|---|---|
| `mount_yoke` | 4 x ISO 4762 M5 x 12 into the body's CNC Kitchen M5 x 9.5 inserts |
| `mount_clamp` | 2 x ISO 4762 M5 x 35 on 2 x ISO 7089 M5 washers, 2 x ISO 4032 M5 nuts |
| pivot (both parts) | ISO 4014 M10 x 60 (plain shank through the tongue), 2 x ISO 7089 M10 washers (same sizes as DIN 125 A), DIN 985 M10 nut |
| link pins A and B | 2 x ISO 4762 M6 x 45, 4 x ISO 7089 M6 washers, 2 x DIN 985 M6 nuts |
| adjustable link | DIN 976-1 M6 threaded rod cut to 60 mm, 4 x ISO 4032 M6 nuts |

Print the yoke with the flat mating face on the bed, the clamp upright, links and rod ends flat. The clamp bore is closed at the top (25 mm bridge) and stops the tube. The fork ears on the clamp are 45 deg triangles, so they print without supports. The printed pin and pivot holes under load are UNTESTED.

### Tilt links

Two links fit the same pins (`mount.link_a`, `mount.link_b`). The link gets 1.1 to 1.2 mm shorter per degree steeper, so 0.1 mm of hole or print error moves the tilt by 0.1 deg at most.

| Link | Parts | Tilt |
|---|---|---|
| adjustable | `mount_rod_end_adjust` on pin A, `mount_rod_end_fixed` on pin B, M6 threaded rod. Fixed end: captive nut in the outer face, jam nut in the window. Adjust end: a nut each side of its wall, the inner one in the window, the outer one between the rod ends | 40 to 60 deg, stepless (`mount.tilt_range`) |
| fixed | `mount_link_45`, `mount_link_50`, `mount_link_55`, one printed bar per angle (`mount.fixed_tilts`). `mount.link` set to one of these angles builds the assembly with that bar, without rod ends, rod and rod nuts, at that tilt | the angle in its name |

### Tilt choice and change

<!-- --8<-- [start:tilt] -->
<!-- --8<-- [start:tilt-choice] -->
Tilt choice. The best angle on this feeder is UNTESTED. Start at the plate set's start tilt: 50 deg for `small_pistol`, `large_pistol` and the one-case plates `45_gap` and `45_acp`, whose wide short cases tip out mouth down only above about 45 to 49 deg (estimate), 45 deg for every other set. Go steeper only for the reason in the table:

<!-- --8<-- [start:tilt-table] -->
| Tilt | When | 9mm capacity, wall / with extender | Link pin to pin |
|---|---|---|---|
| 40 deg | most capacity, range end of this mount | 504 / 1536 | 97.1 mm |
| 45 deg | default, start here | 406 / 1302 | 91.4 mm |
| 50 deg | cases still go in upside down at 45 | 325 / 1100 | 85.6 mm |
| 55 deg | still upside down at 50 | 254 / 934 | 79.7 mm |
| 60 deg | last resort, extender needed for the design fill | 193 / 793 | 73.8 mm |
<!-- --8<-- [end:tilt-table] -->
<!-- --8<-- [end:tilt-choice] -->

<!-- --8<-- [start:tilt-capacity] -->
Capacity counts the cases under a level brass surface as high as the lowest rim point allows (the wall top, or the extender top over its arc), loose packing 0.55 of the case envelope (`layout.capacity`, estimate; the volume the leaning extender takes, 3 to 7 %, is not subtracted). Fill at most 1 kg of brass (about 250 9mm cases, `case_plate.fill_cases`, `case_plate.drag_mass`) on any plate set and at any tilt: the clutch, cap and mount load checks assume no more. The wall alone holds 250 up to 55 deg, the low side limits it. The extender raises that limit by 60 mm and keeps 250 cases in at 60 deg with room to spare, it is not for a larger fill.

<!-- --8<-- [end:tilt-capacity] -->

<!-- --8<-- [start:tilt-change] -->
To change the tilt, switch POWER off and empty the bowl first: the weight of the body turns it steeper at every tilt, so a free pivot lets it drop.

- Fixed link: take the nuts off both link pins while the link still carries the body. Then hold the body by its rim, pull both pins, fit the other bar and both pins, let go, and fit the nuts.
- Adjustable link: the outer nut of the adjust end (between the two rod ends) carries the load. Loosen the inner nut in the window, move the body with the outer nut, then tighten the inner nut against the wall.

Check the tilt with a phone inclinometer laid on the empty case plate, along the slope. The wall top is not parallel to the plate (it falls toward the high side).
<!-- --8<-- [end:tilt-change] -->
<!-- --8<-- [end:tilt] -->
