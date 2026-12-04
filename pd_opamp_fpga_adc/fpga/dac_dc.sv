// dac_dc.sv -- hold the Icepi Zero's AD9708 DAC at a code sent over the serial port, for a DC (code -> volts) calibration.
// Clinic, 4 Dec 2026, by Claude for Sorin. Uses Jason Gallicchio's uart.sv and icepi_adda.lpf unchanged
// (github.com/gallicchio/icepi-zero-dac-adc); the ADC is clocked as in his capture.sv but not read.
//
// Send one byte k at 1,000,000 baud: the DAC goes to code k and stays there; the board echoes k once it holds it.
// The LEDs show the top five bits of the code. At load the DAC sits at mid-scale, 128.
module dac_dc (
    input  logic       clk,         // 50 MHz
    input  logic [7:0] adc_d,
    output logic       adc_clk,
    output logic [7:0] dac_d = 128,
    output logic       dac_clk,
    input  logic       uart_rx,
    output logic       uart_tx,
    output logic [4:0] led
);
    logic adc_clk_r = 0;
    always_ff @(posedge clk) adc_clk_r <= ~adc_clk_r;
    assign adc_clk = adc_clk_r;
    assign dac_clk = ~clk;                          // the DAC latches dac_d half a clock after it changes

    logic [7:0] rx_data;
    logic       rx_valid, tx_busy, tx_start = 0;
    uart_rx #(.CLKS_PER_BIT(50)) rx (.clk(clk), .rx(uart_rx), .data(rx_data), .valid(rx_valid));
    uart_tx #(.CLKS_PER_BIT(50)) tx (.clk(clk), .data(dac_d), .start(tx_start), .busy(tx_busy), .tx(uart_tx));
    always_ff @(posedge clk) begin
        tx_start <= rx_valid;                       // echo one clock later, when dac_d already holds the new code
        if (rx_valid) dac_d <= rx_data;
    end
    assign led = dac_d[7:3];
endmodule
