#!/bin/zsh
# Batch 2026-12-04: boys by age with a state flag (US-wide CDC numbers, the state is the hook) + tallest states ranking (BRFSS 2017). Gemini Algieba x1.4 (closest to the original cedar), app in state_tx. Sequential: parallel runs burn TTS quotas.
cd "${0:A:h}"
for x in state_ca state_tx state_fl state_ny state_pa states_rank; do uv run table.py $x/spec.json > $x.log 2>&1 && echo "✅ $x" || echo "❌ $x (see $x.log)"; done
