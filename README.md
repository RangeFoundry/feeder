<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/RangeFoundry/brand/v2.1.0/feeder/feeder-dark.svg"><img src="https://raw.githubusercontent.com/RangeFoundry/brand/v2.1.0/feeder/feeder-light.svg" width="320" alt="RangeFoundry Feeder"></picture></p>

# Feeder

[![Sponsor](https://img.shields.io/badge/Sponsor-eikelandin-db61a2?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/eikelandin)
[![CI](https://github.com/RangeFoundry/feeder/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/RangeFoundry/feeder/actions/workflows/ci.yml)
[![License: AGPL-3.0 code, CERN-OHL-S-2.0 hardware](https://img.shields.io/badge/license-AGPL--3.0%20code%20%2B%20CERN--OHL--S--2.0%20hardware-blue)](REUSE.toml)
[![Release](https://img.shields.io/github/v/release/RangeFoundry/feeder?sort=semver)](https://github.com/RangeFoundry/feeder/releases/latest)
[![Discord](https://img.shields.io/badge/Discord-join-5865F2?logo=discord&logoColor=white)](https://discord.gg/hUCSjDYNaa)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/static/feeder-render-dark.png">
  <img src="site/static/feeder-render-light.png" alt="Render of the assembled feeder on its tilt mount" width="480">
</picture>

A tilted plate turns under loose pistol brass, and the cases leave base down through a drop tube and a hose. Every part is generated from `feeder/config.py` with [build123d](https://github.com/gumyr/build123d) and exported as STL and STEP for your printer.

Status: early development. No feeder has been built from these files yet, so parts are UNTESTED until printed.

For reloaders who 3D print their own tools and can buy a gear motor, an M18 inductive sensor and metric DIN/ISO hardware. The default feeder holds up to 1 kg of brass (about 250 9mm cases) and prints on a 256 mm bed. Plates for 18 pistol and revolver calibers fit the same body. Press adapters for the hose are not built yet.

## Try it

Install the [Dev Container CLI](https://github.com/devcontainers/cli) and podman (or Docker without `--docker-path podman`), then:

```
devcontainer up --docker-path podman --workspace-folder .
devcontainer exec --docker-path podman --workspace-folder . .venv/bin/python build.py --no-test
```

The first command creates the container. The second writes every part to `build/<name>.stl` and `.step`, and to `build/print/` in print orientation.

Print files are not published until a first feeder is built and tested, so this build is the way to get them. The [configurator](https://rangefoundry.github.io/feeder/configurator/) shows the options and lists the parts to buy for your choice. It packs print files only on a site you build yourself after `build.py --configurator` ([docs/development.md](docs/development.md)).

## Next

- [Build guide](https://rangefoundry.github.io/feeder/): BOM, assembly steps, wiring, safety and first run, tilt and troubleshooting.
- [docs/development.md](docs/development.md): all build flags, the guide site, tests and the simulation.
- [docs/design.md](docs/design.md): every option in `feeder/config.py`, the parts with their hardware, plate sets and the tilt mount.
- [Issues](https://github.com/RangeFoundry/feeder/issues)

## License

- Code (the part generator in `feeder/`, scripts, tests, the simulation, the configurator and site templates) and the documentation and guide text: AGPL-3.0-or-later, see [LICENSE](LICENSE).
- The parts it generates (STL, STEP), their renders and the BOM (`bom/`): CERN-OHL-S-2.0, see [LICENSES/CERN-OHL-S-2.0.txt](LICENSES/CERN-OHL-S-2.0.txt). The configurator's zip and release archive carry it as `LICENSE.txt`.
- The Feeder name and logos, which the site takes from [RangeFoundry/brand](https://github.com/RangeFoundry/brand): no open license, see [LicenseRef-Brand.txt](https://github.com/RangeFoundry/brand/blob/main/LICENSES/LicenseRef-Brand.txt).

The configurator page links the source of the commit the site is built from (`site/scripts/markdown.mts`). A changed configurator links its own source: the repository address is in `guide/configurator.md`.
