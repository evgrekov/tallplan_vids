#!/bin/bash
# 10 stop-motion remixes on old cutouts (no image generation, OpenAI $0); every ~3rd one ends on the app packshot (G31)
cd "$(dirname "$0")"
r() { uv run stopmo_remix.py "$@" 2>&1 | tr '\r' '\n' | grep -v '^ *[0-9]*/[0-9]*s$'; }
r stopmo2 stopmo21 "Topic: a 30-second dead hang from a bar decompresses the spine after a day of sitting and standing; easy daily habit, soft wording, no growth promises. Hook: \"Hang from a bar for 30 seconds. Here's why.\"" ad
r stopmo3 stopmo22 "Topic: wall angels: back against a wall, slide arms up and down; opens rounded shoulders so you stand straighter and look taller. Hook: \"Your shoulders are stealing your height.\""
r stopmo9 stopmo23 "Topic: a weak core lets you slouch; a short daily plank helps hold your spine upright so you look taller. Hook: \"Weak core? You look shorter.\"" skip=glute_bridge_figure,chin_tuck_head
r stopmo7 stopmo24 "Topic: spinal discs hold a lot of water; drinking enough water through the day keeps them healthy and cushioned; soft wording, no growth promises. Hook: \"Your spine needs water too.\"" ad
r stopmo10 stopmo25 "Topic: sports and jumping while you are still growing: active play, good sleep and food help you reach your natural height; soft wording, no promises. Hook: \"Do sports help you grow taller?\""
r stopmo5 stopmo26 "Topic: a pillow that is too thick pushes the head forward all night; a thinner pillow keeps the neck neutral. Hook: \"Is your pillow too thick?\""
r stopmo16 stopmo27 "Topic: sitting for hours compresses the spine; stand up and stretch every 30 to 45 minutes. Hook: \"Sitting all day makes you shorter.\"" ad
r stopmo17 stopmo28 "Topic: track your height once a month, same way every time (morning, barefoot, back to the wall); a steady upward line means you are still growing. Hook: \"Are you still growing? Track it.\"" skip=morning_measure
r stopmo18 stopmo29 "Topic: a 1-minute doorway chest stretch right after waking up opens the shoulders so you start the day standing tall. Hook: \"Do this right after you wake up.\"" skip=relaxed_posture
r stopmo12 stopmo30 "Topic: astronauts get a few centimeters taller in space because gravity stops compressing their spinal discs; on Earth they shrink back. Same thing happens to you overnight in bed. Hook: \"Astronauts get taller in space.\""
