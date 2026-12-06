// dac_vt.sv -- dac_dc.sv for driving the VCO's tuning pin (Vt, Crystek CVCO55BE on CEVAL-055) straight from the Icepi
// Zero's AD9708 DAC. Clinic, 5 Dec 2026, by Claude for Sorin. Uses Jason Gallicchio's uart.sv and icepi_adda.lpf unchanged.
//
// Same as dac_dc.sv except that the DAC starts at, and never goes below, code FLOOR = 144 (+0.50 V by the 4 Dec DAC
// calibration, the CVCO55BE's minimum tuning voltage). A lower code sent is held at FLOOR; the echo returns the code held.
module dac_vt #(parameter logic [7:0] FLOOR = 8'd144) (
    input  logic       clk,         // 50 MHz
    input  logic [7:0] adc_d,
    output logic       adc_clk,
    output logic [7:0] dac_d = FLOOR,
    output logic       dac_clk,
    input  logic       uart_rx,
    output logic       uart_tx,
    output logic [4:0] led
);
    logic adc_clk_r = 0;
    always_ff @(posedge clk) adc_clk_r <= ~adc_clk_r;
    assign adc_clk = adc_clk_r;
    assign dac_clk = ~clk;

    logic [7:0] rx_data;
    logic       rx_valid, tx_busy, tx_start = 0;
    uart_rx #(.CLKS_PER_BIT(50)) rx (.clk(clk), .rx(uart_rx), .data(rx_data), .valid(rx_valid));
    uart_tx #(.CLKS_PER_BIT(50)) tx (.clk(clk), .data(dac_d), .start(tx_start), .busy(tx_busy), .tx(uart_tx));
    always_ff @(posedge clk) begin
        tx_start <= rx_valid;
        if (rx_valid) dac_d <= rx_data < FLOOR ? FLOOR : rx_data;
    end
    assign led = dac_d[7:3];
endmodule
