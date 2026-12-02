#!/usr/bin/env bash
# Publishes the configurator's print files, from a clean checkout on the host, for a release that already exists:
#   ./release-configurator.sh        publish for the version in the release manifest on main (stops if that release does not exist yet)
#   ./release-configurator.sh v1.2.3 publish for that release only
# Publishing builds the print files from the release tag, attaches configurator-<tag>.tar.gz to the release and
# redeploys the site. It never merges the release pull request.
set -euo pipefail
[[ -z "$(git status --porcelain)" ]] || { echo "working tree is not clean" >&2; exit 1; }
git fetch --tags --quiet origin main
# the version in the release manifest on main, so a release pull request merged moments ago is not mistaken for the previous release
tag=${1:-v$(git show origin/main:.release-please-manifest.json | jq -r '.["."]')}
gh release view "$tag" >/dev/null 2>&1 || { echo "release $tag does not exist yet: wait for the Release workflow on main to finish, then run this again" >&2; exit 1; }
back=$(git symbolic-ref --short -q HEAD || git rev-parse HEAD)
trap 'git switch --quiet "$back" 2>/dev/null || git switch --quiet --detach "$back"' EXIT
git switch --quiet --detach "$tag"
rm -rf build/configurator
# the container's .venv was installed from the lock it was created with, not necessarily the tag's
devcontainer exec --docker-path podman --workspace-folder . .venv/bin/pip install --quiet -r pylock.toml
devcontainer exec --docker-path podman --workspace-folder . .venv/bin/python build.py --no-test --configurator
archive=$(mktemp -d)/configurator-$tag.tar.gz
tar -czf "$archive" -C build/configurator .
gh release upload "$tag" "$archive" --clobber
gh workflow run pages.yml
