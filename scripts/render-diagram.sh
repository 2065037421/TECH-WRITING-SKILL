#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <input.html> [output.png] [width] [height]" >&2
  exit 1
fi

INPUT_HTML="$1"
if [[ ! -f "$INPUT_HTML" ]]; then
  echo "Error: input file not found: $INPUT_HTML" >&2
  exit 1
fi

ABS_INPUT="$(cd "$(dirname "$INPUT_HTML")" && pwd)/$(basename "$INPUT_HTML")"

if [[ $# -ge 2 && -n "$2" ]]; then
  OUTPUT_PNG="$2"
else
  OUTPUT_PNG="${ABS_INPUT%.html}.png"
fi

mkdir -p "$(dirname "$OUTPUT_PNG")"

WIDTH="${3:-}"
HEIGHT="${4:-}"

if [[ -z "$WIDTH" || -z "$HEIGHT" ]]; then
  DIMS="$(python3 -c '
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r"viewBox\s*=\s*[\"\x27]\s*[\d.-]+\s+[\d.-]+\s+([\d.]+)\s+([\d.]+)\s*[\"\x27]", text)
if m:
    print(f"{int(round(float(m.group(1))))} {int(round(float(m.group(2))))}")
    sys.exit(0)
mw = re.search(r"width\s*:\s*(\d+)px", text)
mh = re.search(r"height\s*:\s*(\d+)px", text)
if mw and mh:
    print(f"{mw.group(1)} {mh.group(1)}")
    sys.exit(0)
print("920 420")
' "$ABS_INPUT")"
  read -r AUTO_W AUTO_H <<< "$DIMS"
  WIDTH="${WIDTH:-$AUTO_W}"
  HEIGHT="${HEIGHT:-$AUTO_H}"
fi

CHROME_BIN=""
for candidate in \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium" \
  "$(command -v google-chrome 2>/dev/null || true)" \
  "$(command -v chromium 2>/dev/null || true)"; do
  if [[ -n "$candidate" && -x "$candidate" ]]; then
    CHROME_BIN="$candidate"
    break
  fi
done

if [[ -z "$CHROME_BIN" ]]; then
  echo "Error: Chrome or Chromium executable not found." >&2
  exit 1
fi

"$CHROME_BIN" \
  --headless=new \
  --disable-gpu \
  --hide-scrollbars \
  --force-device-scale-factor=2 \
  --window-size="${WIDTH},${HEIGHT}" \
  --screenshot="$OUTPUT_PNG" \
  "file://${ABS_INPUT}" 2>/dev/null

echo "Rendered ${WIDTH}x${HEIGHT} (@2x) -> ${OUTPUT_PNG}"
