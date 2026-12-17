#!/bin/sh
# Movipy pure-Python setup helper (zero Node.js, zero OS FFmpeg required).
#   sh setup.sh              check Python 3.11+ and .venv status, print LIB=<path>
#   sh setup.sh deps [voice] install core pure-Python dependencies (and optional [voice])
set -e

is_lib() { [ -f "$1/AGENTS.md" ] && [ -d "$1/movipy" ]; }
if [ -n "$MOVIPY_HOME" ]; then LIB=$MOVIPY_HOME
elif [ -n "$LEMO_OPUSCAR_HOME" ]; then LIB=$LEMO_OPUSCAR_HOME
elif top=$(git rev-parse --show-toplevel 2>/dev/null) && is_lib "$top"; then LIB=$top
else LIB=$(pwd)
fi

find_py() {
  for c in python3.12 python3.11 python3.13 python3 python; do
    "$c" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null && { echo "$c"; return 0; }
  done
  return 1
}

if [ "$1" = "deps" ]; then
  extra=""
  [ "$2" = "voice" ] && extra="[voice]"
  cd "$LIB"
  if command -v uv >/dev/null 2>&1; then
    [ -x .venv/bin/python ] || uv venv --python 3.11 .venv
    uv pip install --python .venv/bin/python -e ".${extra}"
  else
    py=$(find_py) || { echo "✗ Python 3.11+ required"; exit 1; }
    [ -x .venv/bin/python ] || "$py" -m venv .venv
    .venv/bin/python -m pip install -e ".${extra}"
  fi
fi

if [ -x "$LIB/.venv/bin/python" ]; then
  echo "packages: python ✓ (core ready; optional voice: sh setup.sh deps voice)"
else
  echo "packages: not installed yet (run: sh plugin/skills/movipy/scripts/setup.sh deps)"
fi
echo "LIB=$LIB"
