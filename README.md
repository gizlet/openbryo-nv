# openbryo-nv

Gizlet OS Schema 5 zero-binary launcher shell (`io.gizlet.openbryo-nv`) for running **Fallout: New Vegas** on the shared [`github.com/gizlet/openbryo`](https://github.com/gizlet/openbryo) (`io.gizlet.runtime-openbryo`) engine runtime.

- **Zero binaries**: delegates execution to `runner = "github.com/gizlet/openbryo"`.
- **Zero copyrighted assets**: mounts user-supplied local game data (`[[assets]]` `kind = "dir"`, `mount = "Data"`, `download = false`) read-only from TF2/TF1 storage.
- **Supported local data layouts**:
  - OpenBryo packed standalone (`ports/fallout-new-vegas/.openbryo/pack.json` + `.openbryo/index.obidx`)
  - Full PC / Steam / GOG installation (`Fallout New Vegas/Data/FalloutNV.esm`)
  - Contents of the raw `Data/` directory copied into `ports/fallout-new-vegas/` (`FalloutNV.esm` with the archives)

## Build & Verify Locally

```sh
./scripts/ci.sh
```
