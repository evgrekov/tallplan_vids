#!/bin/zsh
# Batch 2026-12-02: f2_01-10 remixed from existing clips, Gemini TTS, app in 3 (f2_03, f2_06, f2_09).
cd "${0:A:h}"
run() { { uv run gen.py $1/reel.json && uv run render_overlay.py $1/reel.json && uv run assemble.py $1/reel.json } > $1.log 2>&1 && echo "✅ $1" || echo "❌ $1 (see $1.log)" }
for x in f2_01 f2_02 f2_03 f2_04 f2_05; do run $x & done; wait
for x in f2_06 f2_07 f2_08 f2_09 f2_10; do run $x & done; wait
