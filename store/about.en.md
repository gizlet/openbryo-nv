# Fallout: New Vegas (OpenBryo Shell)

Clean-room Gizlet OS Schema 5 launcher shell for **Fallout: New Vegas**, powered by the shared [`github.com/gizlet/openbryo`](https://github.com/gizlet/openbryo) pure-Rust Gamebryo engine runtime (`io.gizlet.runtime-openbryo`).

> **Zero Copyrighted Assets**: This package contains no game data, scripts, audio, meshes, textures, or official artwork from Bethesda Softworks or Obsidian Entertainment. You must supply your own legally owned PC (Steam / GOG) game files.

## How to Provide Game Data

Copy your game data onto your TF2 card (recommended under `ports/fallout-new-vegas/`) or TF1 user partition, then open **Settings → Asset Scan → Build / Update Index** on Gizlet OS:

1. **OpenBryo Packed Standalone (Recommended for RK3326 handhelds)**:
   Bake your own `Data/` with `openbryo pack` (ETC2 textures, Havok collision, streaming cells, voices, and radio), then copy the output folder to `ports/fallout-new-vegas/` containing `.openbryo/pack.json` and `.openbryo/index.obidx`.
2. **Raw PC / Steam / GOG Install**:
   Copy your `Fallout New Vegas/` installation folder (containing `Data/FalloutNV.esm` and `.bsa` archives), or copy the bare `Data/` contents directly into `ports/fallout-new-vegas/`.

## Runtime Highlights

- 108/108 ESM record parsing & 328/328 SCDA bytecode opcodes.
- Havok `bhk*` collision, 1st-person skinned arms & Pip-Boy 3000, animated swinging/sliding doors, and GPU hardware skinning with zero-`discard` Mali-G31 shaders.
- 4-mode dynamic lighting, Pip-Boy wrist light, damped-spring weapon recoil/sway, physical bouncing gore/casings, and per-profile isolated saves under Gizlet OS.
