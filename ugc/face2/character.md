# ugc-blond

Our own UGC character (2026-12-05). Made from a Pexels stock photo (https://www.pexels.com/photo/33008626/) by one OpenAI edit pass (`gpt-image-2.5-flare`, high): younger, chubbier, new nose/lips/eyes, grey hoodie. Clearly a different person from the stock model.

Who: American guy, 19–20, slightly chubby; round full cheeks, soft jaw, wide round nose tip, hazel eyes (read grey-blue in daylight), pale eyebrows and lashes, light freckles, very fair skin with slight redness, platinum-blond tight curly hair, light blond fuzz on chin and upper lip.

Files: `01_base.png` (base, grey hoodie, garden), `02_bedroom_selfie`, `03_car_threequarter`, `04_kitchen_profile`, `05_street_smile`, `00_sheet.jpg`. Prompts: repo `ugc/face2/base.txt`, `ugc/face2/sheet.json`.

Rule: every new frame is ONE edit pass from `01_base.png` (optionally + one sheet shot for the angle), never from a previous derivative. Prompt starts with the `lock` text from `sheet.json`.
