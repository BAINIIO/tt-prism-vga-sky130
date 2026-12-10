"""Pin-level reference model: no DUT counters are read or forced."""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge

PIXELS = 800 * 525


def expected(x, y, phase=0, palette=0):
    hs = int(not 656 <= x < 752)
    vs = int(not 490 <= y < 492)
    stripe = ((x + y - phase) % 64) // 32
    if x >= 640 or y >= 480:
        r = g = b = 0
    elif palette:
        r, g, b = 2 * stripe + 1, 1 - stripe, 2 * (1 - stripe)
    else:
        r, g, b = 2 * stripe, 3 - 2 * stripe, 2 + stripe
    # TinyVGA: bit 0 R1, 1 G1, 2 B1, 3 VS, 4 R0, 5 G0, 6 B0, 7 HS.
    return ((hs << 7) | ((b & 1) << 6) | ((g & 1) << 5)
            | ((r & 1) << 4) | (vs << 3) | ((b >> 1) << 2)
            | ((g >> 1) << 1) | (r >> 1))


async def reset(dut):
    dut.rst_n.value = 0
    for _ in range(4):
        await FallingEdge(dut.clk)
        assert int(dut.uo_out.value) == expected(0, 0)
        assert int(dut.uio_out.value) == int(dut.uio_oe.value) == 0
    dut.rst_n.value = 1


@cocotb.test()
async def timing_animation_controls(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    # 39.722 ns is the 25.175 MHz period rounded to testbench ps resolution.
    cocotb.start_soon(Clock(dut.clk, 39722, unit="ps").start())
    await reset(dut)
    position = 0
    phase = 0
    control = meta = 0
    hs_low = vs_low = active_count = 0
    # First frame advances, second reverses, third underflows to 255,
    # fourth advances through wrap to zero, fifth verifies the result.
    for frame, requested in enumerate((0, 3, 1, 2, 0)):
        dut.ui_in.value = requested | 0xFC  # unused inputs must not affect video
        dut.uio_in.value = 0xA5 ^ frame
        for pixel in range(PIXELS):
            old_control = control
            control, meta = meta, requested
            if position == PIXELS - 1:
                phase = (phase + (-1 if old_control & 1 else 1)) % 256
            position = (position + 1) % PIXELS
            await FallingEdge(dut.clk)
            x, y = position % 800, position // 800
            actual = int(dut.uo_out.value)
            assert actual == expected(x, y, phase, control >> 1), (
                f"frame={frame}, x={x}, y={y}, phase={phase}, "
                f"control={control}: got {actual:02x}")
            assert int(dut.uio_out.value) == 0
            assert int(dut.uio_oe.value) == 0
            hs_low += not bool(actual & 0x80)
            vs_low += not bool(actual & 0x08)
            if x >= 640 or y >= 480:
                assert actual & 0x77 == 0, "RGB must be black throughout blanking"
            else:
                active_count += 1
        assert hs_low == 96 * 525
        assert vs_low == 2 * 800
        assert active_count == 640 * 480
        assert phase == (1, 0, 255, 0, 1)[frame]
        hs_low = vs_low = active_count = 0
        dut._log.info("Verified full frame %d (phase %d)", frame, phase)
    # Reset while the raster is running, with controls asserted.
    dut.ui_in.value = 3
    for _ in range(1234):
        await FallingEdge(dut.clk)
    await reset(dut)
    for n in range(1, 5):
        await FallingEdge(dut.clk)
        assert int(dut.uo_out.value) == expected(n, 0, 0, int(n >= 2))
