import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ClockCycles


def expected(x, y, phase=0, palette=0):
    hs = int(not 656 <= x < 752)
    vs = int(not 490 <= y < 492)
    s = ((x + y - phase) >> 5) & 1
    if x >= 640 or y >= 480:
        r = g = b = 0
    elif palette:
        r, g, b = 2*s + 1, 1-s, 2*(1-s)
    else:
        r, g, b = 2*s, 2*(1-s)+1, 2+s
    return (hs << 7) | ((b&1)<<6) | ((g&1)<<5) | ((r&1)<<4) | (vs<<3) | ((b>>1)<<2) | ((g>>1)<<1) | (r>>1)


@cocotb.test()
async def test_project(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    cocotb.start_soon(Clock(dut.clk, 40, unit="ns").start())
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    assert int(dut.uo_out.value) == expected(0, 0)
    dut.rst_n.value = 1
    # Check every pixel of the first line and start of the second line.
    for n in range(1, 803):
        await FallingEdge(dut.clk)
        assert int(dut.uo_out.value) == expected(n % 800, n // 800), f"pixel {n}"
        assert int(dut.uio_oe.value) == 0
        assert int(dut.uio_out.value) == 0
    # Change palette, allowing two clocks for input synchronizers.
    dut.ui_in.value = 2
    for n in range(803, 810):
        await FallingEdge(dut.clk)
        if n >= 805:
            assert int(dut.uo_out.value) == expected(n % 800, n // 800, palette=1)
