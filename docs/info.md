<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

A 4-bit synchronous up/down counter. `ui_in[1]` (EN) enables counting; `ui_in[0]` (DIR)
selects the direction: `1` counts up, `0` counts down. The counter wraps naturally
(`F -> 0` when counting up, `0 -> F` when counting down) because the arithmetic is
performed on a 4-bit vector.

The 4-bit value is decoded combinationally into the seven segments `a..g`, driven on
`uo_out[6:0]` with bit 0 = segment `a` ... bit 6 = segment `g`, active high
(common-cathode display). Values `10..15` are shown as `A b C d E F`.
`uo_out[7]` is tied low. All unused bidirectional pins are driven low
(`uio_out = 0`, `uio_oe = 0`).

Reset is synchronous and active low: when `rst_n` is low, the counter is cleared to 0
on the next rising clock edge.

## How to test

1. Apply reset: hold `rst_n = 0` for at least one clock, the display shows `0`.
2. Set `ui_in = 2'b11` (DIR=1, EN=1) and step the clock: the display counts `1, 2, 3, ...`.
3. Set `ui_in = 2'b10` (DIR=0, EN=1): the display counts down.
4. Set `ui_in[1] = 0`: the display holds its current value.

A self-checking testbench covering reset, up, down, hold and both wrap-around cases is
in `test/`; the same sequence was also run against the post-synthesis gate-level netlist.

## External hardware

A 7-segment LED display (common cathode) connected to `uo_out[6:0]`, plus two push
buttons or switches on `ui_in[0]` and `ui_in[1]`.
