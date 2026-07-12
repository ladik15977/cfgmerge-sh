#!/usr/bin/env bash
set -euo pipefail

root_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
tmpdir=$(mktemp -d)
cleanup() {
  rm -rf "$tmpdir"
}
trap cleanup EXIT

cat > "$tmpdir/base.json" <<'JSON'
{
  "service": {
    "name": "env-audit",
    "timeout": 30
  },
  "checks": ["permissions", "owners"],
  "features": {
    "strict": false,
    "redact": true
  },
  "debug": true
}
JSON

cat > "$tmpdir/overlay.json" <<'JSON'
{
  "service": {
    "timeout": 45
  },
  "checks": ["permissions", "secrets"],
  "features": {
    "strict": true
  },
  "debug": null
}
JSON

"$root_dir/bin/cfgmerge" "$tmpdir/base.json" "$tmpdir/overlay.json" > "$tmpdir/merged.json"

python3 - "$tmpdir/merged.json" <<'PY'
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert data["service"]["name"] == "env-audit"
assert data["service"]["timeout"] == 45
assert data["checks"] == ["permissions", "secrets"]
assert data["features"]["strict"] is True
assert data["features"]["redact"] is True
assert "debug" not in data
PY

cat > "$tmpdir/bad.json" <<'JSON'
[]
JSON

if "$root_dir/bin/cfgmerge" "$tmpdir/bad.json" > "$tmpdir/bad.out" 2> "$tmpdir/bad.err"; then
  echo "expected non-object input to fail" >&2
  exit 1
fi

grep -q "top-level" "$tmpdir/bad.err"

if "$root_dir/bin/cfgmerge" "$tmpdir/missing.json" > "$tmpdir/missing.out" 2> "$tmpdir/missing.err"; then
  echo "expected missing input to fail" >&2
  exit 1
fi

grep -q "missing.json" "$tmpdir/missing.err"
echo "ok"
