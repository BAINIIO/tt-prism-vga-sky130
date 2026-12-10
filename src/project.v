`default_nettype none
// Prism: animated diagonal stripes, inspired by the VGA Playground Stripes preset.
module tt_um_bainiio_prism_vga (
    input wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input wire ena, clk, rst_n
);
    // 800 clocks/line, 525 lines/frame; active region starts at (0,0).
    reg [9:0] x, y;
    reg [7:0] phase;
    // Two-stage synchronizers for asynchronous input switches.
    (* async_reg = "true" *) reg [1:0] ctrl_meta, ctrl;
    wire frame_end = (x == 10'd799) && (y == 10'd524);
    always @(posedge clk) begin
        if (!rst_n) begin
            x <= 0; y <= 0; phase <= 0;
            ctrl_meta <= 0; ctrl <= 0;
        end else begin
            ctrl_meta <= ui_in[1:0];
            ctrl <= ctrl_meta;
            if (x == 10'd799) begin
                x <= 0;
                if (y == 10'd524) y <= 0;
                else y <= y + 10'd1;
            end else x <= x + 10'd1;
            if (frame_end) begin
                if (ctrl[0]) phase <= phase - 8'd1;
                else phase <= phase + 8'd1;
            end
        end
    end
    // Negative-polarity sync: H front/sync/back = 16/96/48, V = 10/2/33.
    wire active = (x < 10'd640) && (y < 10'd480);
    wire hs = !((x >= 10'd656) && (x < 10'd752));
    wire vs = !((y >= 10'd490) && (y < 10'd492));
    wire [7:0] diagonal = x[7:0] + y[7:0] - phase;
    wire stripe = diagonal[5];
    wire [1:0] r = active ? (ctrl[1] ? {stripe,1'b1} : {stripe,1'b0}) : 2'b00;
    wire [1:0] g = active ? (ctrl[1] ? {1'b0,!stripe} : {!stripe,1'b1}) : 2'b00;
    wire [1:0] b = active ? (ctrl[1] ? {!stripe,1'b0} : {1'b1,stripe}) : 2'b00;
    // TinyVGA Pmod: HS B0 G0 R0 VS B1 G1 R1, MSB to LSB.
    assign uo_out = {hs,b[0],g[0],r[0],vs,b[1],g[1],r[1]};
    assign uio_out = 8'b0;
    assign uio_oe = 8'b0;
    wire _unused = &{ena,ui_in[7:2],uio_in,diagonal[7:6],diagonal[4:0]};
endmodule

`default_nettype wire
