# Prism — Interactive VGA Graphics ASIC

[![GDS](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/gds.yaml/badge.svg)](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/gds.yaml)
[![Docs](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/docs.yaml/badge.svg)](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/docs.yaml)
[![Tests](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/test.yaml/badge.svg)](https://github.com/BAINIIO/tt-prism-vga-sky130/actions/workflows/test.yaml)

A 1x1 Tiny Tapeout Sky130 design producing 640×480 VGA at 25.175 MHz.
Diagonal color stripes animate once per frame. Input 0 reverses motion;
input 1 selects a second palette. Outputs follow the TinyVGA Pmod mapping,
with RGB black throughout horizontal and vertical blanking.

See [design documentation](docs/info.md) for timing, pinout, controls and tests.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
pip install -r test/requirements.txt
python test/check_metadata.py
make -C test
```

Icarus Verilog is required. The pin-level test checks five complete VGA frames,
control synchronization, animation wraparound, unused outputs and reset.
The same test runs against the hardened netlist in GitHub Actions.

GitHub Actions uses Tiny Tapeout's Sky130 flow for hardening, precheck,
gate-level simulation and the [layout viewer](https://bainiio.github.io/tt-prism-vga-sky130/).
The hardening clock constraint is 39.721945 ns (25.175 MHz).
Generating build artifacts does not submit the design for fabrication.
