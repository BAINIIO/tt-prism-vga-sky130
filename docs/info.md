## How it works

Prism is a single-tile (1x1) Sky130 design generating animated diagonal stripes
without a framebuffer, multiplier, or generated clock. Supply a 25.175 MHz pixel
clock. Each frame contains 800 clocks per line and 525 lines, giving approximately
59.94 Hz vertical and 31.469 kHz horizontal refresh.

| Interval | Horizontal clocks | Vertical lines |
| --- | ---: | ---: |
| Visible | 640 | 480 |
| Front porch | 16 | 10 |
| Negative sync pulse | 96 | 2 |
| Back porch | 48 | 33 |

Reset is synchronous and active low. It sets the raster position, phase, and both
input synchronizer stages to zero. The raster starts with visible pixel (0,0).
RGB is zero throughout both horizontal and vertical blanking; sync runs continuously.

The stripe selector is bit 5 of `(x + y - phase)`, making alternating 32-pixel
bands with a 64-pixel period. Phase changes by one at the end of every frame:
input 0 low increments it (toward increasing x+y), high decrements it. The
8-bit phase wraps in either direction. Input 1 selects the palette. Both controls
pass through two flip-flops; a palette change takes effect after two clock edges
and may occur within a frame. Direction is sampled at the frame boundary.
Switch debouncing is not provided.

| Palette | Stripe 0 RGB (2 bits/channel) | Stripe 1 RGB |
| --- | --- | --- |
| 0 (cool) | (0,3,2) | (2,1,3) |
| 1 (warm) | (1,1,2) | (3,0,0) |

TinyVGA dedicated output mapping:

| Output bit | Signal |
| --- | --- |
| 0 | R1 (MSB) |
| 1 | G1 (MSB) |
| 2 | B1 (MSB) |
| 3 | VSYNC (active low) |
| 4 | R0 (LSB) |
| 5 | G0 (LSB) |
| 6 | B0 (LSB) |
| 7 | HSYNC (active low) |

Inputs 2–7 and bidirectional inputs are unused. All bidirectional output values
and output enables are zero. `ena` is unused; the Tiny Tapeout harness selects
the design externally. Keep it selected for normal operation.

## How to test

Connect a TinyVGA Pmod and VGA monitor. Supply exactly 25.175 MHz and hold reset
low for several clock edges before releasing it. Observe moving diagonal stripes;
set input 0 high to reverse motion and input 1 high to switch colors.

For local simulation, install Icarus Verilog and Python 3.11–3.13, then run from
the repository root:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
pip install -r test/requirements.txt
python test/check_metadata.py
make -C test
```

The cocotb reference model checks every output pin at every pixel over five full
frames, including sync widths and porches, all blanking, diagonal colors, both
palettes, two-clock control latency, forward/reverse animation, phase underflow
and overflow, and unused pins. It also checks reset during operation. It never
forces or reads internal RTL state. Enable waveform dumping with
`make -C test COMPILE_ARGS=-DDUMP_WAVES` if needed.

For a hardened netlist, place `gate_level_netlist.v` in `test/`, set `PDK_ROOT`
to an installation containing `sky130A`, and run `make -C test GATES=yes`.
RTL simulation does not establish routed area, timing closure, or DRC/LVS.
Run the Tiny Tapeout SKY hardening flow to verify the 1x1 implementation before
submission. No hardening results are included in this source repository.

Local validation on 2026-12-10: Icarus Verilog 13.0, cocotb 2.0.1, Python
3.13.9. `make -C test` passed (1 test, 0 failures, 0 skips), checking
2,100,000 raster clocks plus reset checks in about 59 seconds. The metadata
checker and standalone RTL compile also passed. Sky130 hardening, fabrication precheck, gate-level simulation and viewer deployment
run remotely through the repository's existing GitHub Actions workflows. See the
[GDS workflow](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/gds.yaml)
for the reports and artifacts corresponding to each source commit. No local PDK
installation is required. The hardening constraint is 39.721945 ns; resizer repair
uses slow/max-RC, fast/min-RC and nominal corners. Setup, hold, slew and capacitance
checks cover every signoff corner. Functional tests are identical for RTL and gates.

## External hardware

TinyVGA Pmod, VGA monitor, Tiny Tapeout demo board, and a 25.175 MHz clock source.

Workshop reference: https://tinytapeout.com/guides/advanced-workshop/
