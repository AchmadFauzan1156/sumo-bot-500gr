# Sumo Bot 500 g

A remote-controlled **mini sumo robot** (100 × 100 mm, 500 g class) built from FDM-printed ABS parts, a custom two-layer PCB and an ESP32-C3 that talks to a Bluetooth gamepad. Everything needed to build one is in this repository: the Fusion 360 model, print-ready STL files, a 1:1 cutting template for the steel front plate, PCB fabrication files and a full technical document.

<p align="center">
  <img src="docs/images/front.jpg" width="49%" alt="Front three-quarter render">
  <img src="docs/images/rear.jpg" width="49%" alt="Rear three-quarter render">
</p>

> **Status:** design complete, not yet built or tested. Chassis revision **L**, main board revision **4**. Firmware is not written yet.

## Highlights

- **95 × 94.5 × 80.5 mm** footprint, leaving room inside the 100 mm box for print tolerance.
- **150 g of printed ABS**, 443 g total with a 104 g soft-lead ballast pack under the floor; 72 % of the weight sits on the drive wheels.
- **Galvanised steel blade** (0.8 mm) over a 24° printed wedge. It is held with foam tape, not screws, so a bent plate is swapped in minutes.
- **Service-friendly layout.** The top shell lifts off after two M3 screws from above. Each wheel module (motor, mount, hub, tyre) slides out sideways after one M3 screw from below.
- **Rounded underside.** Everything behind the axle stays inside an R18.8 mm arc around the wheel centre, and the corner in front of each wheel is rounded R5, so the body never touches the ring before the tyres do when the robot is tipped.
- **3S from three 1S packs.** Three 500 mAh LiPo cells with Losi connectors are put in series by the PCB itself. A balance header lets a standard 3S charger top them up in place.
- **Overcurrent protection.** A T3A glass fuse sits right after the battery input (FSI rule 4.9).

## Hardware

| Block | Part |
|---|---|
| Controller | ESP32-C3 SuperMini, socketed |
| Motor driver | TB6612FNG module, 1.2 A continuous / 3.2 A peak per channel |
| Logic supply | Mini-360 buck converter set to 5.0 V, 1N5819 into the ESP32 |
| Motors | 2 × N20 12 V, 3 mm D-shaft (HPCB 50:1 recommended) |
| Wheels | Printed 35 × 30 mm hubs, silicone tyres, ≈ Ø38 mm fitted |
| Battery | 3 × 1S 500 mAh LiPo, Losi connectors, 9.9–12.6 V |
| Remote | Fantech WGP15 gamepad over Bluetooth LE |
| Extras | KCD11 rocker switch, 2-wire voltmeter, two status LEDs, JST-XH for every peripheral |

<p align="center">
  <img src="docs/images/pcb.jpg" width="70%" alt="Main board render">
</p>

The board is 78.6 × 29.5 × 1.6 mm, two layers, all through-hole so it can be soldered by hand. ERC passes with zero errors and every net is routed. Run the Fusion DRC against your fab's rules before ordering. Circuit description, design rules, net list, assembly and bring-up tests are in [`docs/dokumentasi-pcb-induk-rev4.pdf`](docs/dokumentasi-pcb-induk-rev4.pdf).

## Repository layout

```
cad/        Fusion 360 model (.f3d), STEP export, front plate template (PDF + DXF), model scripts
stl/        Ten printable parts, already oriented for printing
pcb/        Schematic (.sch), board (.brd), Gerber zip, generator scripts
docs/       Technical documents for the robot and the main board (PDF, Indonesian), renders
```

## Building one

1. **Print** the parts in `stl/` in ABS: 0.2 mm layers, 4 walls, 40 % gyroid for the chassis, wedge and shell, 100 % for the wheel hubs. Use an enclosure and a 100–110 °C bed.
2. **Cut the blade** from 0.8 mm galvanised steel with `cad/pola-seng-depan-rev-l.pdf`, printed at 100 %. Check the 50 mm scale bar first.
3. **Order the PCB** from `pcb/pcb-robot-sumo-3s-rev4-gerber.zip`, then solder it. Set the Mini-360 to 5.0 V **before** plugging in the ESP32 and the driver.
4. **Assemble** following section 7 of the technical document: inserts, ballast, wheel modules, wedge, plate, board, batteries, shell.

The full procedure, wiring tables, pin map, BOM, weight and thrust calculations, battery safety notes and a test plan with blank result columns are in [`docs/dokumentasi-robot-sumo-rev-l.pdf`](docs/dokumentasi-robot-sumo-rev-l.pdf).

## Expected performance

Calculated, not measured:

| Motor | Free speed | Stall push (both motors) |
|---|---|---|
| Generic N20 1000 rpm | 2.0 m/s | ≈ 95 gf |
| N20 HPCB 30:1 | 2.2 m/s | ≈ 410 gf |
| N20 HPCB 50:1 | 1.3 m/s | ≈ 705 gf |

With the 50:1 gearbox the tyres slip before the motors stall, so traction (≈ 270–430 gf depending on the ring surface) is the real limit. The nose lifts above about 0.84 g of acceleration, so the firmware should ramp the PWM.

## Roadmap

- [ ] ESP32-C3 firmware: gamepad input, PWM ramping, battery monitor, link-loss failsafe
- [ ] Build and run the test plan in the technical document
- [ ] Measure real push force and update the numbers above
- [ ] Fusion DRC pass and first PCB order

## Rules referenced

Generic mini sumo limits (100 × 100 mm, 500 g) and the FSI robot sumo rules at [fsi.co.jp/sumo-e](https://www.fsi.co.jp/sumo-e/): overcurrent protection (4.9), no damage to the ring surface (7.2) and robot markings (23).
