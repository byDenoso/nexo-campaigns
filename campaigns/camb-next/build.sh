#!/usr/bin/env bash
# Rebuild the environment used for every measurement in this campaign:
# CAMB 1.6.6 from its public source distribution, with the one-line-group
# patch of patches/0001-guard-redshift-merge.patch, plus camb-next 0.3.1.dev1.
#
# Usage: ./build.sh [WORKDIR]      (default: ./_build)
# Needs: Linux x86_64, Python >= 3.10, GNU Fortran, make, patch, unzip, network.
set -euo pipefail

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
WORK="${1:-$HERE/_build}"
CAMB_SHA=9856202a5c05570256e52377b20431891c7b08b2e9c334e141fd08d2a085516f
PATCH_SHA=71b4b045a89d3ccef52326c1ccf1a7e64d4c8d0dff664a5bbb73eae1d4713ff4
SNAP_SHA=b15c978b75658f372edcc24265638c3c66e9786d56ffea04e0fcb2970853a2e1
SNAP="$HERE/source/camb-next-0.3.1.dev1-source-snapshot.zip"
PATCH="$HERE/patches/0001-guard-redshift-merge.patch"

mkdir -p "$WORK"
cd "$WORK"

echo "$PATCH_SHA  $PATCH" | sha256sum --check --quiet
echo "$SNAP_SHA  $SNAP"   | sha256sum --check --quiet

python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r "$HERE/requirements.txt"

python -m pip download --quiet --no-deps --no-binary :all: camb==1.6.6 -d sdist
echo "$CAMB_SHA  sdist/camb-1.6.6.tar.gz" | sha256sum --check --quiet

rm -rf camb-1.6.6 camb-next
tar xzf sdist/camb-1.6.6.tar.gz
patch -d camb-1.6.6 -p1 < "$PATCH"
python -m pip install --quiet --no-deps --no-build-isolation ./camb-1.6.6

unzip -q "$SNAP"
python -m pip install --quiet --no-deps -e ./camb-next

python - <<'PY'
import camb, camb_next, hashlib, pathlib
lib = pathlib.Path(camb.__file__).parent / "camblib.so"
print("camb", camb.__version__, "camblib.so sha256", hashlib.sha256(lib.read_bytes()).hexdigest())
print("camb-next", getattr(camb_next, "__version__", "0.3.1.dev1"))
PY

(cd camb-next && python -m pytest -q tests)
