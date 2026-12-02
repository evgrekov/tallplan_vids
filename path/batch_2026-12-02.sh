#!/bin/zsh
# Batch 2026-12-02: 10 new final heights, app in 3 (170, 180, 193). Gemini TTS only.
cd "${0:A:h}"
for cm in 152 155 158 163 170; do uv run path.py $cm/spec.json > $cm.log 2>&1 && echo "✅ $cm" || echo "❌ $cm" & done; wait
for cm in 175 180 185 193 198; do uv run path.py $cm/spec.json > $cm.log 2>&1 && echo "✅ $cm" || echo "❌ $cm" & done; wait
