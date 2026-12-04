## Commands

Run these in the dev container: `devcontainer up --docker-path podman --workspace-folder .`, then prefix `devcontainer exec --docker-path podman --workspace-folder .` (drop `--docker-path podman` with Docker). Its `pylock.toml` holds wheels for x86_64 Linux only ([docs/development.md](docs/development.md#dependencies)).

- Build every part: `.venv/bin/python build.py` (builds, then runs the tests); `--no-test` builds only. All flags: [docs/development.md](docs/development.md#build-and-test).
- Tests: `.venv/bin/python -m pytest -q -n 4 --dist loadfile --cov`, then `.venv/bin/coverage report --rcfile=sim/.coveragerc` (the `feeder` and `sim` coverage floors).
- Lint and types: `.venv/bin/ruff check .`, `.venv/bin/basedpyright --pythonpath .venv/bin/python` (tools from `requirements-dev.txt`).
- Guide site: `.venv/bin/pip install -r requirements-guide.txt`, `.venv/bin/python build.py --no-test --guide`, `.venv/bin/mkdocs build --strict`.
- After a change of `requirements.txt`: `python3 tools/lock.py` (needs uv 0.10 or newer).
- Changed-files check, the local form of the CI jobs `build` (`.github/workflows/pages.yml`) and `lint-python`: `.venv/bin/ruff check . && .venv/bin/basedpyright --pythonpath .venv/bin/python && .venv/bin/python -m pytest -q -n 4 --dist loadfile --cov && .venv/bin/coverage report --rcfile=sim/.coveragerc && .venv/bin/python build.py --no-test --guide && .venv/bin/mkdocs build --strict`.
- Every push to `main` and every published release deploys the build guide site (`.github/workflows/pages.yml`, no path filter): that deploy is part of a normal reviewed merge.

<!-- cedarloom start -->
- Before changing this repository, working on its issues or pull requests, or researching two or more items: load `cl-workflow:workflow` when the cl-workflow plugin is installed, except `/cl-workflow:lite`, whose gate loads it.
- The risk class of a change sets the workflow depth, the review loop and the model; the workflow skill holds the mapping. Repo rules in `AGENTS.md` names what is critical or elevated here beyond the generic classes.
- Open questions go, with your recommendations, where the task brief sends them, else into one issue per task in the issue tracker the project names, else the report. Only while the user allows terminal questions, ask with the question tool (Claude Code: `AskUserQuestion`) instead: one decision per question, related ones in one call.
- Before every push, after your last edit: run the changed-files check that Commands names. Never use `--no-verify`.
- main stays releasable. A red main is fixed before anything else merges.
- Name in one line of the report what you left out as speculative.
- A new dependency needs recent releases and a size that fits, and the pull request names it and why; a few own lines beat one.
- Code your change writes keeps the repository's layers (imports point down, never up), clear module boundaries and interfaces, one source of truth, and names and structure a reader follows without the history. Code that gets a test takes the time, randomness and I/O it uses as parameters.
- Dead code or a structural problem found outside the task becomes, only where the task brief allows issues, an issue whose text holds "maintenance pass", in the tracker the project names unless an open issue there already names it; otherwise a line in the report.
- Tests follow the Tests section of `AGENTS.md`.
- UI code follows the styleguide and tokens that Pointers links: use a token wherever one covers the role.
- Every change considers the targets under Every change considers. Before changing an area with a footgun doc, read that doc.
- The agent, Git and file edits run on the host. Installs, builds, lint, tests and local MCP or browser tools run in the dev container: prefix `devcontainer exec --workspace-folder .`, compound commands as `devcontainer exec --workspace-folder . sh -lc '...'`. If the container cannot start, report it and stop that command.
<!-- cedarloom end -->

## Repo rules

- Critical: part geometry and the safety, wiring and first-run text of the build guide. A wrong change ships a part or step that fails on a real feeder.
- Print files stay unpublished until a first feeder is built and tested: no release attaches them.

## Tests

- The coverage floors stay: `feeder` in `[tool.coverage.report]` of `pyproject.toml`, `sim` in `sim/.coveragerc`.

## Every change considers

- Every option in `feeder/config.py` and every plate set ([docs/design.md](docs/design.md)), printable on a 256 mm bed.
- The build guide site: the `/next/` edition from `main` and the root edition from the latest release, and the configurator ([docs/development.md](docs/development.md#build-guide-site)).

## Pointers

- `docs/agents/`: domain docs, issue tracker, triage labels and the bots (`bots.md`).
- [docs/development.md](docs/development.md): build flags, the guide site, tests and the simulation. [docs/design.md](docs/design.md): the options and parts.
- Commit subjects and pull request titles follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) (`.github/workflows/pr-title.yml`).
