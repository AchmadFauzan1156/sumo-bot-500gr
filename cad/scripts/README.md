# Model scripts

These Fusion 360 Python scripts rebuild the whole rev L assembly from scratch.

| File | Purpose |
|---|---|
| `b.py` | Builds every part, runs the clearance, disassembly and mass checks, exports STEP/F3D/STL |
| `lib.py` | Sketch and extrude helpers used by `b.py` |
| `det.py` | Detailed off-the-shelf parts (motors, cells, PCB, modules, connectors, screws) |
| `rr.py` | Local render presets used for the images in `docs/` |
| `ori.py` | Re-orients the exported STL files for printing |
| `pola.py` | Generates the 1:1 front plate template (HTML and DXF) |
| `pcb.json` | Board outline, holes and part positions shared with the PCB generator |

Run from Fusion (Utilities → Scripts and Add-Ins, or any script runner) with this folder as the working directory, or set `SUMO_DIR` to its path before executing `b.py`. The PCB surface textures `dt.png`/`db.png` are produced by `pcb/scripts/tex.py` from the Gerber files.
