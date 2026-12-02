#!/bin/zsh
# Batch 2026-12-02: 10 new tables on Gemini TTS, app in 3 (growth_boys, left_boys, left_girls).
cd "${0:A:h}"
run() { uv run table.py $1/spec.json > $1.log 2>&1 && echo "✅ $1" || echo "❌ $1 (see $1.log)" }
for x in growth_boys done_boys done_girls left_boys left_girls; do run $x & done; wait
for x in men_country women_country screens_off protein water; do run $x & done; wait
