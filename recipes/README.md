# Native Dependency Recipes (Android arm64-v8a, API 26+, 16KB)

Cross-compilation recipes for native C libraries needed by heavier Python wheels:
- `zlib.sh` — compression base library (used by Pillow, etc.)
- Planned next: `libpng.sh`, `libjpeg-turbo.sh`, `freetype.sh` (to build `Pillow`)
