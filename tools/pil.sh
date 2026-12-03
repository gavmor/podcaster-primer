#!/bin/sh
# Run a Python tool that needs Pillow. Same idea as py.sh, but for the manual
# visual aids rather than the CI checks: Pillow is deliberately not a CI
# dependency, so this uses python3 if it can import PIL and otherwise borrows
# a throwaway environment from uv.
if python3 -c "import PIL" 2>/dev/null; then
  exec python3 "$@"
elif command -v uv >/dev/null 2>&1; then
  exec uv run --no-project --with pillow python "$@"
else
  echo "Pillow not found: run 'pip install pillow' (in a venv) or install uv" >&2
  exit 1
fi
