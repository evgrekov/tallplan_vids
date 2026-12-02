#!/bin/zsh
# Batch 2026-12-02: 10 animated comment replies, Gemini TTS, app in 3 (liam, mason, emma).
cd "${0:A:h}"
for x in noah ava liam zoe ethan mason lily lucas emma owen; do
  uv run family.py $x/spec.json > $x.log 2>&1 && echo "✅ $x" || echo "❌ $x (see $x.log)"
done
