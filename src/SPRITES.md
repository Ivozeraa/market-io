# Market.io — spritesheets 128×128

The game uses two transparent WebP atlases. Every source frame is exactly 128×128 pixels. The PNG copies are included as lossless editing sources.

## Player atlas
- File: `assets/player-128.webp` (also `assets/player-spritesheet-128.png`)
- Canvas: 512×512 pixels
- Grid: 4 columns × 4 rows
- Frame: 128×128 pixels
- Rows: front/down, left, right, back/up
- Columns: four animation frames for each direction
- The renderer samples the correct frame with nearest-neighbor/pixelated rendering.

## Product atlas
- File: `assets/products-128.webp` (also `assets/products-spritesheet-128.png`)
- Canvas: 512×256 pixels
- Grid: 4 columns × 2 rows
- Frame: 128×128 pixels
- Order: rice, beans, milk, pasta, sugar, oil, apple crate; final cell is unused.

The HTML loads the optimized WebP files at `./assets/`. If an image has not loaded yet, the original procedural pixel-art fallback is used.
