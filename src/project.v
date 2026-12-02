/*
 * Copyright (c) 2024 Ai Yuanfei
 * SPDX-License-Identifier: Apache-2.0
 *
 * Tiny Tapeout (SKY130) demo: 4-bit up/down counter + 7-segment display
 *
 *   ui_in[0]    : direction, 1 = count up, 0 = count down
 *   ui_in[1]    : count enable
 *   uo_out[6:0] : 7-segment segments a..g (bit0 = a ... bit6 = g), active high
 *   uo_out[7]   : tied to 0
 *
 * Synchronous, active-low reset. No latches: every register is clocked.
 */

`default_nettype none

module tt_um_example (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  // ---------------------------------------------------------------- control
  wire up_en  = ui_in[0];  // 1: increment, 0: decrement
  wire cnt_en = ui_in[1];  // 1: counting enabled

  // ---------------------------------------------------------------- counter
  reg [3:0] count;

  always @(posedge clk) begin
    if (!rst_n)
      count <= 4'd0;
    else if (cnt_en)
      count <= up_en ? (count + 4'd1) : (count - 4'd1);  // natural 4-bit wrap
  end

  // ------------------------------------------------------- 7-seg decoder
  // Bit order {g,f,e,d,c,b,a}, i.e. bit0 = segment a
  function [6:0] seg7;
    input [3:0] v;
    begin
      case (v)
        4'h0: seg7 = 7'b0111111;
        4'h1: seg7 = 7'b0000110;
        4'h2: seg7 = 7'b1011011;
        4'h3: seg7 = 7'b1001111;
        4'h4: seg7 = 7'b1100110;
        4'h5: seg7 = 7'b1101101;
        4'h6: seg7 = 7'b1111101;
        4'h7: seg7 = 7'b0000111;
        4'h8: seg7 = 7'b1111111;
        4'h9: seg7 = 7'b1101111;
        4'hA: seg7 = 7'b1110111;
        4'hB: seg7 = 7'b1111100;
        4'hC: seg7 = 7'b0111001;
        4'hD: seg7 = 7'b1011110;
        4'hE: seg7 = 7'b1111001;
        4'hF: seg7 = 7'b1110001;
      endcase
    end
  endfunction

  // ---------------------------------------------------------------- outputs
  assign uo_out  = {1'b0, seg7(count)};  // uo_out[7] fixed to 0
  assign uio_out = 8'b0;                 // unused -> 0
  assign uio_oe  = 8'b0;                 // unused -> 0

  // Consume unused inputs so the linter stays quiet
  wire _unused = &{1'b0, ena, uio_in};

endmodule
