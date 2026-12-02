# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, Timer

# 7-segment patterns, bit0 = segment a ... bit6 = segment g (active high)
SEG = {
    0x0: 0x3F, 0x1: 0x06, 0x2: 0x5B, 0x3: 0x4F,
    0x4: 0x66, 0x5: 0x6D, 0x6: 0x7D, 0x7: 0x07,
    0x8: 0x7F, 0x9: 0x6F, 0xA: 0x77, 0xB: 0x7C,
    0xC: 0x39, 0xD: 0x5E, 0xE: 0x79, 0xF: 0x71,
}


# Settle time after a clock edge before sampling.
# RTL simulation has zero-delay combinational logic, but the gate-level netlist
# is compiled with -DUNIT_DELAY=#1, so clock-to-Q plus the 7-segment decode
# chain needs more than 1 ns to settle. 20 ns is still well inside the 100 ns
# clock period.
SETTLE_NS = 20


def expect(count):
    """uo_out value expected for a given counter value."""
    return SEG[count & 0xF] & 0x7F  # uo_out[7] must stay 0


async def step(dut, cycles=1):
    await ClockCycles(dut.clk, cycles)
    await Timer(SETTLE_NS, unit="ns")


async def check(dut, count, tag):
    got = int(dut.uo_out.value)
    exp = expect(count)
    dut._log.info("%-10s uo_out=0b%s (expect 0b%s)",
                  tag, format(got, "08b"), format(exp, "08b"))
    assert got == exp, "%s: uo_out=0x%02X, expected 0x%02X" % (tag, got, exp)
    assert int(dut.uio_out.value) == 0, "uio_out must be 0"
    assert int(dut.uio_oe.value) == 0, "uio_oe must be 0"


@cocotb.test()
async def test_up_down_counter(dut):
    dut._log.info("Start")

    clock = Clock(dut.clk, 100, unit="ns")  # 10 MHz
    cocotb.start_soon(clock.start())

    dut.ena.value = 1
    dut.uio_in.value = 0

    # ---- reset ----
    dut.rst_n.value = 0
    dut.ui_in.value = 0
    await step(dut, 3)
    await check(dut, 0, "reset")

    # ---- count up 5 ----
    dut.rst_n.value = 1
    dut.ui_in.value = 0b0000_0011   # DIR=1 (up), EN=1
    await step(dut, 5)
    await check(dut, 5, "up x5")

    # ---- count down 2 ----
    dut.ui_in.value = 0b0000_0010   # DIR=0 (down), EN=1
    await step(dut, 2)
    await check(dut, 3, "down x2")

    # ---- enable low: hold ----
    dut.ui_in.value = 0b0000_0000   # EN=0
    await step(dut, 4)
    await check(dut, 3, "hold")

    # ---- wrap 0 -> F ----
    dut.ui_in.value = 0b0000_0010   # down
    await step(dut, 4)
    await check(dut, 0xF, "wrap to F")

    # ---- wrap F -> 0 ----
    dut.ui_in.value = 0b0000_0011   # up
    await step(dut, 1)
    await check(dut, 0, "wrap to 0")

    # ---- sweep the whole decade while counting up ----
    for i in range(1, 11):
        await step(dut, 1)
        await check(dut, i & 0xF, "sweep %d" % (i & 0xF))
