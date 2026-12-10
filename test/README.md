# Prism functional verification

Run `make -C test` from the repository root with Icarus Verilog installed and
the Python environment from `requirements.txt` activated. Run
`python test/check_metadata.py` to check the manifest and interface metadata.

`test.py` models only the external interface. It verifies every raster clock
across five frames: 640×480 active pixels in an 800×525 raster, sync pulses,
porches, RGB blanking, both palettes, synchronized controls, animation in both
directions, phase wraparound, unused pins, and reset during operation.

For gate-level simulation, put the hardened Verilog netlist at
`test/gate_level_netlist.v`, set `PDK_ROOT` to a directory containing `sky130A`,
and run `make -C test GATES=yes`. GitHub Actions supplies these automatically.
Both simulations run the same functional test without internal state access.

Waveforms are optional: run `make -C test COMPILE_ARGS=-DDUMP_WAVES` to write
`test/tb.vcd`, then open it with GTKWave or Surfer. Leave dumping off for normal
full-frame regression runs to avoid large waveform files.
