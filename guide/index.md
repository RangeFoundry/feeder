---
title: Introduction
hide:
  - toc
---

<div class="feeder-hero" markdown>
<div class="feeder-hero__text" markdown>
<p class="feeder-hero__eyebrow">Parametric brass collator for reloading</p>

# Build a 9mm case feeder

<p class="feeder-hero__lead">A tilted plate turns under loose brass and drops the cases base down into a hose to the press. Every part is generated from <code>feeder/config.py</code> and exported as STL and STEP.</p>
<p class="feeder-hero__actions"><a class="md-button md-button--primary" href="configurator/">Open the configurator</a> <a class="md-button" href="#build-in-this-order">Read the build guide</a></p>
</div>
<figure class="feeder-hero__figure">
--8<-- "guide/generated/side-view.md"
</figure>
</div>

!!! warning "Untested design"

    No feeder has been built from these files yet. Sizes marked unverified come from seller listings: measure on delivery.

<div class="feeder-intro" markdown>

## Overview

<div class="feeder-cards" markdown>
<div class="feeder-card" markdown>
<p class="feeder-card__label">WHAT IT IS</p>

Brass goes into the bowl in any orientation. An inductive sensor stops the motor when the tube is full.
</div>
<div class="feeder-card" markdown>
<p class="feeder-card__label">WHO IT IS FOR</p>

For reloaders who 3D print their own tools and can buy a gear motor, an M18 inductive sensor and metric DIN/ISO hardware. The default feeder holds up to 1 kg of brass (about 250 9mm cases) and prints on a 256 mm bed.
</div>
<div class="feeder-card" markdown>
<p class="feeder-card__label">HOW IT WORKS</p>

The plate pockets take base-down cases. Mouth-down cases sit high and fall back at the tilt. Cases leave base down (mouth up) through the drop tube.
</div>
</div>

![Render of the assembled feeder on its tilt mount](assets/feeder-light.png#only-light)
![Render of the assembled feeder on its tilt mount](assets/feeder-dark.png#only-dark)

## Build in this order

<div class="feeder-rows" markdown>

1. [Configurator](configurator.md): pick your options to see the parts to buy, and on a site built with print files get the print files too. Print files are not published until a first feeder is built and tested: build them yourself with `build.py --configurator` (docs/development.md in the repository).
1. [BOM](bom.md): tick the parts off as you buy and print them.
--8<-- "guide/generated/assembly-row.md"
1. [Wiring](wiring.md): the electronics box, with the sensor and diode checks.
1. [Safety and first run](safety.md): read it before the first power-up. How to stop the feeder, what goes into the bowl, the stop test before each session and the first-run checks.
1. [Tilt and capacity](tilt.md): set the tilt last. When to go steeper, and the capacity per angle.
1. [Troubleshooting](troubleshooting.md): symptoms, causes and the config value or part to change.

</div>

## Plate sets

Plates for pistol and revolver calibers fit the same body: one plate per group below, or a tighter plate for a single caliber. Pick one in the [configurator](configurator.md).

--8<-- "guide/generated/plate-groups.md"

## Start at 45 degrees for 9mm

<div class="feeder-tilt" markdown>

--8<-- "docs/design.md:tilt-table"

</div>

Fill at most 1 kg of brass (about 250 9mm cases) on any plate set. [Tilt and capacity](tilt.md) has the start tilt of the other plate sets and how to change the tilt.

</div>

## Assembly steps

--8<-- "guide/generated/steps.md"

## Printing

Every printed part prints without supports, except a few small support islands on the body core, the drop tube and the clamp. `build.py` writes each part in print orientation to `build/print/`.
