---
title: Wiring
---

# Wiring

!!! warning "Untested design"

    Seller listings disagree on the sensor output type (NPN normally closed in one, PNP normally open in another). Check the sensor as below before you wire it, and the relay module's mounting holes against `electronics.relay_holes`.

- The 12 V supply feeds the PWM controller, the timer relay and the sensor through the switch, a 1 A time-lag fuse (this wiring covers the 1240 winding only, [check the winding](#check-the-motor-winding-on-delivery)) and a series diode (D1) that blocks a reversed supply.
- A second diode (D2) across the motor line, after the relay contact, clamps the kick when the contact opens.
- The motor runs through the relay contact (module mode P8, held while the sensor output is low). It stops when brass stays in front of the sensor for longer than the relay delay, or when the sensor loses power or a wire breaks.

## Check the sensor on delivery

The listings do not agree on the output type, and this wiring needs NPN normally closed (brown +12 V, blue 0 V, black output).

1. Power the sensor from the 12 V supply.
2. Put the 10 kΩ resistor between brown and black.
3. Set a multimeter to DC volts and read black to blue with no metal in front of the sensor face, then with a steel plate against it.

| No metal | Steel | Type |
|---|---|---|
| near 0 V | near 12 V | NPN normally closed: use it |
| near 12 V | near 0 V | NPN normally open: not for this wiring |
| near 12 V | near 12 V | PNP, or the output does not switch: not for this wiring |
| near 0 V | near 0 V | output stuck on: not for this wiring |

## Check the motor winding on delivery

The fuse value follows the motor winding, and the stall current in the listing is the seller's figure. Tell the winding apart with a meter, never by stalling the motor: its stall torque is far above the gearbox limit, and the 1 A fuse can open within the test.

1. Unplug the motor and set the meter to its lowest resistance range.
2. Touch the probes together and note the reading.
3. Read across the two motor terminals (encoder variant: its two motor leads) at three shaft positions and take the middle reading.
4. Subtract the probe reading.

| Result | Winding | Time-lag fuse, 5 x 20 mm |
|---|---|---|
| about 4.6 Ω (12 V over 2.60 A) | 1240, load at most 0.70 A | 1 A (Littelfuse 0218001.MXP) |
| about 1.7 Ω (12 V over 7.0 A) | 1280, load at most 1.60 A | none: this wiring does not cover it, return or replace the motor |
| any other | not known | 1 A if the result is 4.5 to 5.2 Ω, else return or replace the motor. The stall current is 11.5 V (12 V less about 0.45 V across D1, estimate) over the result plus about 0.16 Ω for a 1.5 m motor cable (0.41 V at 2.60 A, BOM, estimate). That range keeps the stall at least 2.1 A for the rule below (11.5 V over 5.36 Ω is 2.15 A) and at most 2.6 A, the rating of the motor-line wire and motor cable (BOM; 11.5 V over 4.5 Ω is 2.56 A). A longer motor cable, the box wiring, the fuse, the relay contact and the controller lower the stall current further (unverified) |

Load and stall currents are the seller's maximum figures at 12 V ([listing](https://microdcmotors.com/product/12v-24v-high-torque-low-speed-dc-motor-with-encoder-self-locking-model-nfp-5840-31zy-en)), so the resistances are estimates. The rule: the fuse rating is at least 1.25 times the load current and at most the stall current over 2.1.

The 1280 winding needs a fuse of 2.0 to 3.33 A by the rule (1.25 times 1.60 A, 7.0 A over 2.1), more than this wiring is sized for: the motor and relay lines are 0.34 mm² wire, the thickest the GX12 solder cups take, and the BOM asks for motor-line wire and motor cable rated for at least the 2.60 A stall current of the 1240 winding, not the 7.0 A stall of the 1280 winding, which is also above the 5 A rating of D1 (BOM).

What the 1 A fuse covers on the 1240 winding:

- It holds 150 % of its rating ([data sheet](https://www.littelfuse.com/~/media/electronics/datasheets/fuses/littelfuse_fuse_218_datasheet.pdf.pdf)).
- A stall at full knob (100 % duty, [controller listing](https://scccltd.com/products/12v-30v-10a-pwm-dc-motor-speed-controller)) opens it within 120 s only if the stall current reaches 210 % of its rating, 2.1 A (data sheet). The listing gives 2.60 A as a maximum, not a minimum: 11.5 V over your winding reading is the estimate (12 V less about 0.45 V across D1, estimate), and the wires make the real stall current lower still (by how much is unverified).
- A short behind it opens it if the supply holds its limit (105 to 150 % of the supply's rating, unverified; the example adapter's data sheet gives 110 to 150 %, BOM): within 10 s on the 3 A supply (315 to 450 %). The BOM asks for a 3 A supply because the jack and the switch ahead of the fuse are rated 5 A. An adapter with hiccup protection may cut out first and leave the fuse whole: unplug the supply before you look for a fault.
- Below full knob the fuse sees a lower current, so a stall heats the winding and may not open the fuse at all. The duty below which it no longer opens within 120 s is not known (unverified: it depends on the controller and the winding): the clutch check stays the real protection.

## Wire the box

The lid has the plug pin map and the polarity of the supply jack engraved in its outer face, from the same data as the board: check a plug against it before you close the box.

<div data-buildguide="board" data-board="wiring"></div>

## Check the diodes before the fuse goes in

With the wiring done, the fuse out and the motor plug out, set the meter to the diode range.

1. **D2.** Red probe on pin 2 of the motor socket, black on pin 1: a low reading (about 0.1 to 0.4 V, estimate). Swap the probes: open.
2. **D1.** Red probe on the fuse contact in the holder half whose lead goes to D1, black on the K1 VCC screw: a low reading. Swap the probes: open.

| Reading | Fault |
|---|---|
| D2 open both ways | D2 is missing or open |
| D2 low both ways | a short |
| D2 open first, low after the swap | D2 is the wrong way round, and it would short the controller output when the relay closes |
| D1 open first, low after the swap | D1 is the wrong way round |

## First power-up, before the plate and the cap go on

Turn the knob to the lowest setting, plug in the motor and the sensor, keep metal away from the sensor face, fit the fuse and switch on. Turn the knob up until the motor turns.

1. **Direction.** The hub must turn counter-clockwise seen from above (`case_plate.direction` 1; clockwise for -1). If it does not, switch off, unplug the supply and swap the two cores at the motor terminals (encoder variant: at the joint to its two motor leads). Never swap them at the controller, the relay or the plugs: D2 sits on the box side of the plug, so the plug pins, the lid map and D2 stay correct.
2. **Sensor at the relay input.** Read the black core against the blue at the sensor socket's solder cups 3 and 2: the relay input is the sensor's load. The heat shrink over these cups stays unshrunk until this step is done (step D).
    - No metal in front: the reading must be at most 0.2 V, the module's low-level limit (seller sheet), and the motor turns. A higher reading, with the motor still or turning: the sensor's on-state voltage is outside the module's limit, use another sensor.
    - Steel plate at the sensor face: the motor must stop after the relay delay and stay stopped for a minute. Take the steel away: it starts again.
    - The motor does not stop while the sensor's own LED changes: the sensor leaks enough current to hold the input. Switch off, solder a 2.2 kΩ resistor from black to brown at the sensor socket's solder cups (0.07 W at 12 V, estimate) and test again. If it still does not stop, use another sensor.
    - When the sensor passes, shrink the tubes over the cups.

## Motor noise on the sensor line

Keep the sensor cable apart from the motor cable down the stand, or cross it at right angles, and use a round two-core motor cable (BOM).

At the first run, at each knob position: let the motor run with the sensor clear, then hold steel to the sensor face (or let the tube fill). The motor must stop after the relay delay and stay stopped for a minute.

If the relay chatters, or the motor fails to stop at some knob positions only, solder a 0.1 µF ceramic capacitor across the motor terminals ([Pololu on motor noise](https://www.pololu.com/docs/0J15/9)). Fit it only if the test shows the fault.
