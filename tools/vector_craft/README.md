# Vector Craft integration

[Vector Craft / ArtCraft](https://github.com/storytold/vectorcraft) is an optional
open-source (MIT OR Apache-2.0) Rust vector editor. RAZ Vector uses it for two things
only:

1. **SVG round-trip verification** — `vectorcraft-cli info` / `convert` proves an
   exported SVG is valid for an independent engine.
2. **Editable master hand-off** — `raz_vector.py open-in-vectorcraft` opens the SVG
   master in the desktop GUI for human editing.

It is **not vendored** here. The upstream Linux binaries are ~127 MB per engine and
there is no ARM64 build, so shipping them would bloat the repository and mislead the
mobile target. Download them yourself:

```bash
# AppImage (desktop Linux); place in ~/Downloads or set RAZ_ART_DOWNLOADS_DIR
# https://github.com/storytold/vectorcraft/releases
```

## How discovery works

`engines/vector_studio_v{1,2}/core/vectorcraft.py` looks for, in order:

1. `VECTORCRAFT_APPIMAGE` (explicit path)
2. `RAZ_ART_DOWNLOADS_DIR` or `~/Downloads` → newest `vectorcraft-*.appimage`
3. `runtime/bin/vectorcraft-cli` (only if you extracted it yourself)
4. `vectorcraft-cli` on `PATH`

It never modifies the AppImage; extraction is read-only into a temporary directory.

## Check your installation

```bash
python3 tools/vector_craft/verify_vectorcraft.py
```

## Effect Craft

The same pattern applies to [Effect Craft](https://github.com/storytold/effectcraft)
(`core/effectcraft_bridge.py`), used for optional Lottie/motion work. Both are optional:
SVG, EPS and PNG output never require them.

## Licensing

Both are dual-licensed `MIT OR Apache-2.0`. If you redistribute a bundle that includes
them, carry `LICENSE-MIT` and `LICENSE-APACHE` plus upstream copyright notices. See
`docs/LICENSING.md`.
