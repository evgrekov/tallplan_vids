#!/bin/zsh
# Batch 2026-12-04: US boys by age + average man in the 5 biggest states (CDC BRFSS 2017), Gemini TTS, app in 2 of 6 (usa_boys, state_tx). Sequential: parallel runs burn TTS quotas.
cd "${0:A:h}"
for x in usa_boys state_ca state_tx state_fl state_ny state_pa; do uv run table.py $x/spec.json > $x.log 2>&1 && echo "✅ $x" || echo "❌ $x (see $x.log)"; done
