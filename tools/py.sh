#!/bin/sh
# Run a Python tool that needs pypdf. Uses python3 if pypdf is importable (CI, a venv);
# otherwise falls back to uv, which fetches the pinned pypdf in a throwaway environment.
if python3 -c "import pypdf" 2>/dev/null; then
  exec python3 "$@"
elif command -v uv >/dev/null 2>&1; then
  exec uv run --no-project --with-requirements "$(dirname "$0")/requirements.txt" python "$@"
else
  echo "pypdf not found: run 'pip install -r tools/requirements.txt' (in a venv) or install uv" >&2
  exit 1
fi
