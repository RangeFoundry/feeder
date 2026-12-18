# Development

Building, testing, the build guide site and the simulation. The design reference is in [design.md](design.md).

## Build and test

Run in the container (prefix `devcontainer exec --docker-path podman --workspace-folder .`):

| Command | Result |
|---|---|
| `.venv/bin/python build.py` | builds every part into `build/<name>.stl` and `.step`, then runs the tests |
| `.venv/bin/python build.py --no-test` | builds only |
| `.venv/bin/python build.py --assembly` | also `build/assembly/`: `feeder.step` (part tree) and `feeder.3mf` |
| `.venv/bin/python build.py --variants` | also `build/variants/<split>/` for each `body.split`: body parts and plate, with an `assembly/` folder |
| `.venv/bin/python build.py --plates` | also `build/plates/<set>/` for each plate set: plate, exit insert, drop tube and the drop chain parts `drop_spacer`, `drop_angled` and `drop_hose_adapter` |
| `.venv/bin/python build.py --configurator` | also `build/configurator/`: the print files of every option combination (body split, plate set, extender, tilt link, tube shape, hub) as `<hash>.stl`, identical parts stored once, and `manifest.json` with the part files and BOM rows per choice |
| `.venv/bin/python -m pytest -q` | tests only. `-n 4 --dist loadfile` runs the test files on 4 cores |
| `.venv/bin/python -m pytest -q -n 4 --dist loadfile --cov` | tests with coverage, fails below the `feeder` floor |
| `.venv/bin/coverage report --rcfile=sim/.coveragerc` | after the test run: coverage summary of `sim`, fails below its floor |

Coverage:

- Floors: `feeder` in `[tool.coverage.report]` of `pyproject.toml`, `sim` in `sim/.coveragerc`. CI (`ci.yml`, job `build`) runs both on the whole suite.
- The floors are fixed at 80 percent ([Testing](https://github.com/LandinHaus/handbook/blob/main/docs/testing.md#coverage)).
- Not measured: `sim/__main__.py` (CLI of the hours-long sweeps). `feeder/export.py` (assembly export) runs its STEP/3MF export only in `build.py --assembly`, so its tests-only coverage is low.

## Dependencies

| File | Role |
|---|---|
| `requirements.txt` | every pin of the environment, the file Dependabot updates |
| `pylock.toml` | what the dev container and CI install: the same pins with the wheels and hashes for x86_64 Linux and CPython 3.14 |

- After a change of `requirements.txt`, on the host or in the container, run `python3 tools/lock.py`. It needs [uv](https://docs.astral.sh/uv/) 0.10 or newer on the PATH (in the container: `pipx install uv`) and writes the same file on any host.
- When a bump brings in a new dependency, the script locks it and the test names it: pin it in `requirements.txt` and run the script again.
- `tests/test_lock.py` fails while `pylock.toml` or a pin repeated in `pyproject.toml` differs from `requirements.txt`.

## Build guide site

The build guide is a MkDocs site with [BuildGuide](https://github.com/LandinHaus/buildguide) core 0.4.0 (`mkdocs.yml`, `hooks/buildguide.py`, pages in `guide/`): introduction, BOM checklist, wiring board and 3D assembly view from `feeder/guide.py`, the introduction's side view from `feeder/side_view.py` (a cut through the assembly), tilt and capacity from `docs/design.md`. Nothing generated is committed. In the container:

```
.venv/bin/pip install -r requirements-guide.txt
.venv/bin/python build.py --no-test --guide   # build/guide/{buildguide.json,manifest.json}, guide/generated/assembly/
.venv/bin/mkdocs build --strict               # site/
```

`requirements-guide.txt` pins exact versions of every package this adds to the locked environment. To regenerate the pins after changing `mkdocs`, `mkdocs-material`, `jsonschema` or `pylock.toml`: in a new venv on Python 3.14, run `pip install -r pylock.toml` and `pip freeze`, then `pip install mkdocs==... mkdocs-material==... jsonschema==...` and `pip freeze` again, and write the packages the second freeze adds below the first two lines. BuildGuide core 0.4.0 is vendored in `vendor/buildguide-0.4.0.tar.gz` and checked against `vendor/buildguide-0.4.0.SHA256SUMS`. To run the Playwright and axe WCAG 2.2 AA accessibility check on `site/`:

```
.venv/bin/pip install -r requirements-a11y.txt
.venv/bin/python -m playwright install chromium
REQUIRE_SITE_A11Y=1 .venv/bin/python -m pytest tests/test_site_a11y.py -q
```

`.github/workflows/ci.yml` runs the tests and builds the guide on every pull request (job `build`, a required check). `.github/workflows/pages.yml` calls the shared Pages workflow of [LandinHaus/workflows](https://github.com/LandinHaus/workflows/blob/main/docs/ci-conventions.md#publishing-to-pages) with the build command, the output folder `site` and the release tag pattern. A run after each Release workflow run and a manual run on `main` build both editions into one site and deploy it to GitHub Pages:

| Edition | Built from | Print files of the configurator |
|---|---|---|
| root | the newest release whose tag matches `v<major>.<minor>.<patch>`, from its tag | from the release's `configurator-<tag>.tar.gz` |
| `/next/` | `main`, with `SITE_NEXT=true`, without search indexing | none |

- If a build fails, nothing is deployed. A pull request only builds itself merged into `main`, as the root.
- The build command runs in the release tag's tree too, so it uses only files every release has.
- The shared workflow passes no `GITHUB_TOKEN` to the build, so `hooks/repo_facts.py` calls the GitHub API without one. When that call is rate-limited, the deployed header has no version, stars or forks.
- The `github-pages` environment must allow deployments from `main`.
- `site_url` in `mkdocs.yml` reads `SITE_URL`; the build command sets it to the `/next/` address for that edition.

Logo and favicon:

- `guide/assets/logo.svg` (light scheme), `logo-dark.svg` and `favicon.svg` (light and dark through `prefers-color-scheme`) use the brass and slate tokens of `guide/stylesheets/extra.css`.
- `logo-black.svg`, `logo-white.svg`, `mark-black.svg` and `mark-white.svg` (the gear without the text) are one-colour versions for print and other backgrounds.
- The link preview `guide/assets/social-card.png` is written by `tools/social_card.py` from the logo, the light tokens and `site_description`. After changing one of them, run `.venv/bin/pip install playwright==1.64.0`, `.venv/bin/python -m playwright install chromium` and `.venv/bin/python tools/social_card.py`, and commit the card.

The configurator page (`guide/configurator.md`, `guide/javascripts/configurator.js`) picks the options, lists the parts and the BOM for the choice and zips the print files in the browser.

- It reads `build/configurator/` through `hooks/configurator_files.py`, or falls back to the metadata-only `build/guide/manifest.json` from `build.py --guide` so options and parts to buy stay interactive without print files. Run `build.py --no-test --configurator` before `mkdocs build` to include the STL files locally.
- CI does not build the print files: `./release-configurator.sh` builds them from the release tag and attaches them to the release as `configurator-<tag>.tar.gz` and starts `pages.yml`, whose build of the root puts them on the site.
- `/next/`, a release without that file and local builds without them show a notice for the missing print files while keeping the options and parts-to-buy list interactive. Print files are not published until a first feeder is built and tested, so no release has that file.

Print orientation: `build/<name>.stl` and `.step` are in the modelled orientation (assembly frame for the body). `build/print/<name>.stl` is each part as it goes on the bed (`feeder/printing.py`): flipped where it prints upside down, turned across the bed diagonal where it is wider than the bed.

## Simulation

`sim/` simulates brass on the turning plate in MuJoCo (`pip install -e .[sim]`, already in `pylock.toml`) and estimates cases per hour, pocket fill, case orientation at the exit and plate torque for a tilt and plate speed. It runs slower than real time (about 3 to 4 s of computing per simulated second with 250 cases), so a sweep takes hours. In the container:

| Command | Result |
|---|---|
| `.venv/bin/python -m sim run --tilt 45 --rpm 1.5` | one point after one warm-up turn, metrics as JSON |
| `.venv/bin/python -m sim sweep --tilt 38,45,52,62 --rpm 0.75,1.5,3,6.5` | grid into `build/sim/sweep.csv`; a stopped sweep resumes, at most 6 workers |
| `.venv/bin/python -m sim sweep --tilt 40,60 --rpm 1.5 --start dumped,tilt_change` | other starts of the pile (below), `--start` takes `settled`, `dumped`, `tilt_change`, `dumped_tilt_change`, `stacked` |
| `.venv/bin/python -m sim run --tilt 0 --rpm 6 --cases 40 --seconds 4 --start stacked --wiper-h 1.5` | the wiper arm in the model (`track.wiper_h`), a two case column over every pocket in the 60 deg before the exit (below) |
| `.venv/bin/python -m sim sweep --plate 9mm_luger,small_pistol --case 9mm_luger --out build/sim/pockets.csv` | one case size on several plate sets (`--plate` takes `case_plate.caliber` values, `--case` a `calibers.table` key) |
| `.venv/bin/python -m sim plot` | `build/sim/sweep.png`: cases per hour, fill with its 95 % interval, torque |
| `.venv/bin/python -m sim calibrate measured.csv` | fits friction and case centre of mass to hardware runs (columns `tilt`, `rpm`, `cases_per_h`, `base_down_share`) into `build/sim/calibration.csv` |

### Result columns

| Column | Meaning |
|---|---|
| `valid` | false when a case went through the deck outside the opening (`lost`, with where in `lost_at`) or the deepest contact overlap (`deepest_mm`) is above 3 mm, a case wall plus the hull error: a model fault, so `plot` leaves the point out |
| `spilled` | cases over the wall from the first step (`spilled_at`, the first 50) |
| `overfill` | cases that found no room below the wall top on their way back |
| `extender` | the extender is fitted: `--cases` is more than the wall holds at the steeper of the tilt and the tilt the run starts at (`layout.capacity`) |
| `deepest_mm`, `deepest_pair`, `deep_share` | how far the soft contacts give. `deep_share` is the share of checks with a contact overlap above 1.5 mm |
| `wrong_upper` | upper bound on cases leaving mouth down or sideways |
| `standing`, `doubles` | counted once per pass in the exit zone (the gate lap angles either side of the exit, the opening's radii): cases that stand upright above pocket level, and cases with another case directly above them. They count from the first counted step, in the `stacked` start from the first step |

The wiper arm is in the model when `track.wiper_h` is set.

### Approximations

Take the numbers as trends until calibrated:

- The plate collider is a convex decomposition of the CAD plate (CoACD): hulls reach up to 0.26 mm into the pockets (`sim.pocket_hull_threshold`) and up to 0.8 mm into the air elsewhere (`sim.hull_threshold`).
- Deck, band, gate and wall are boxes round the bowl (`sim.segments`).
- A case is a capsule against other cases, with flat end discs against the feeder. Two cases on top of each other have round ends on each other: at a working tilt the upper one slides off its column within about 0.1 s, so stacks and standing cases did not reach the exit in the runs so far and `standing` and `doubles` stayed 0, also with `--start stacked`. The wiper is therefore tested on the flat plate (`--tilt 0`), where the columns ride to it.
- One friction value (`case_plate.drag_mu`) for every contact. Case mass and centre of mass (`sim.case_mass`, `sim.com_ratio`) are estimates, unverified.

### MuJoCo version

Every result row names the version (`mujoco`), and `sweep` refuses to resume a CSV with rows of another version (pass a new `--out`), so one file holds one version.

The result tables below are from before MuJoCo 3.17.0. One point of the current-wall table (45 deg, 1.5 rpm, 250 cases, start `settled`, one seed) was rerun on one machine with four versions. Every exit was base down. Every rerun is valid except 3.17.0, whose deepest overlap is above 3 mm:

| MuJoCo | Cases per hour | Fill (95 % interval) | Exits in 3 turns | Deepest overlap | `deep_share` |
|---|---|---|---|---|---|
| result table | 1,530 | 50 % | | | |
| 3.16.0 | 1,590 | 52 % (43 to 62 %) | 53 | 2.5 mm | 0.3 % |
| 3.17.0 | 1,770 | 58 % (49 to 68 %) | 59 | 6.0 mm | 0.5 % |
| 4.0.0 | 1,650 | 54 % | 55 | 2.0 mm | 0.5 % |
| 4.0.1 | 1,740 | 57 % | 58 | 2.0 mm | 0.3 % |

- 3.17.0 changed when the constraint solvers stop, so a PGS model (`sim/model.py`) can stop at other iterations ([changelog](https://mujoco.readthedocs.io/en/stable/changelog.html)).
- The model keeps `tolerance="1e-5"`. With `tolerance="0"` (every PGS iteration) the same point gave 1,830, 1,860 and 1,590 per hour on 3.16.0, 3.17.0 and 4.0.1, deepest overlap 2.3, 2.1 and 1.8 mm, and one spill on 4.0.1: it removes the deep overlap of 3.17.0, not the version dependence.
- 4.0.0 changed nativeccd collision and multicontact generation, and 4.0.1 fixed multicontact on cylinder edges, which reaches the end discs and the cylinders of the feeder ([4.0.0](https://github.com/google-deepmind/mujoco/releases/tag/4.0.0), [4.0.1](https://github.com/google-deepmind/mujoco/releases/tag/4.0.1)).
- The 3.16.0 and 3.17.0 fills lie inside each other's 95 % interval, and both 4.0 fills lie inside the 3.17.0 interval, so the tables stand as trends on 4.0.1 too.
- The rate moved by 11 % between 3.16.0 and 3.17.0, and the 3.16.0 rerun is 4 % off the table, so the MuJoCo version is not the only thing that moves it: the table is from another machine and from before later changes to `sim/` and the other packages.

### Results, earlier wall

250 9mm cases, 9mm plate, wall 125, about 3 counted turns per point, one seed. Cases per hour and pocket fill:

| Tilt | 0.75 rpm | 1.5 rpm | 3 rpm | 6.5 rpm |
|---|---|---|---|---|
| 38 deg | 885, 59 % | 1,920, 63 % | 2,700, 45 % | 6,500, 49 % |
| 45 deg | 1,005, 67 % | 1,920, 63 % | 2,640, 43 % | 3,770, 28 % |
| 52 deg | 660, 44 % | 1,320, 44 % | 1,920, 31 % | 2,860, 22 % |
| 62 deg (extender) | 375, 25 % | 510, 17 % | 660, 11 % | 520, 4 % |

- Wall falling at 15 deg: every point is valid, and every case left base down, about 600 exits in all. Plate torque peaks at 0.72 Nm, below the low slip estimate of 0.84 Nm.
- Case centre of mass at 0.33 and 0.39 of the length from the base (38 and 45 deg, 1.5 and 3 rpm) moves the rate between 1,200 and 3,780 per hour, still all base down. The farther the centre of mass from the base, the lower the fill.
- 9mm cases on the small_pistol plate (larger pockets) at 45 deg: 1,650 per hour at 1.5 rpm and 2,400 at 3 rpm, all base down.

### Results, current wall

The results above are from the wall that fell at 15 deg. With the current wall (top falling at 15 deg, 45 mm floor, `body.heap_angle` 25) and the 200 deg extender leaning 25 deg, 250 cases, one seed, every point valid and every exit base down. Start `settled`, spills counted from the first step, none in any run:

| Tilt | 1.5 rpm | 3 rpm |
|---|---|---|
| 40 deg | 1,920, 63 % | 2,880, 47 % |
| 45 deg | 1,530, 50 % | 2,880, 47 % |
| 60 deg (extender) | 360, 12 % | 1,020, 17 % |

45 deg at 0.75 rpm, on MuJoCo 4.0.1 on the machine of the version table: 915 per hour, 61 %, valid, every exit base down (1,740 at 1.5 rpm there).

Other starts, 1.5 rpm, cases spilled of 250 (cases per hour). Spills count from the first step, none in any run:

| Start | 40 deg | 45 deg | 60 deg (extender) |
|---|---|---|---|
| `dumped`: all 250 hit the plate together at the speed of a fall from the wall top | 0 (1,800) | 0 (1,710) | 0 (810) |
| `tilt_change`: settled at the far end of 40 to 60 deg, then the tilt changes in 1 s (extender fitted) | 0 (1,620) | not run | 0 (630) |
| `dumped_tilt_change`: dumped at the far end, then the tilt change | 0 (1,500) | not run | 0 (570) |

`dumped` with the extender fitted at 40 and 45 deg: 0 spilled (1,530 and 1,560). The dump starts the pile on the plate with the fall speed along gravity, it does not pour a stream over the rim, so a pour from beyond the high wall is not simulated.

## Pull requests and releases

- Pull request titles follow Conventional Commits (`feat:`, `fix:`, `docs:`, ...), because the squash merge uses the title as the commit message and the check `conventional` verifies it.
- release-please keeps one release pull request open from those commits.
- The maintainer merges the release pull request by hand once its checks pass; that tags the version and creates the GitHub Release. No workflow merges it.
- `./release-configurator.sh` (from a clean checkout) then publishes the configurator's print files for the version in the release manifest on main. The tag and GitHub Release appear only after the Release workflow finishes; until then the script stops with a message, so run it again once it has.

CI runs its own pull request checks (`ci.yml`, `pr-title.yml`), a deviation from the CI checklist in LandinHaus/workflows [`docs/ci-conventions.md`](https://github.com/LandinHaus/workflows/blob/main/docs/ci-conventions.md), which asks for its shared `gates.yml`. [RangeFoundry/.github#16](https://github.com/RangeFoundry/.github/issues/16) moves them to `gates.yml` after the docs pass.
