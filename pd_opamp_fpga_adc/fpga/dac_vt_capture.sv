// dac_vt_capture.sv -- dac_vt.sv and Jason Gallicchio's capture.sv in one design: the DAC holds the VCO's tuning voltage
// while the ADC records the phase detector (through the OPA2356 stage). Clinic, 5 Dec 2026, by Claude for Sorin. The capture
// logic is capture.sv's (github.com/gallicchio/icepi-zero-dac-adc); his uart.sv and icepi_adda.lpf are used unchanged.
//
// Bytes from the laptop at 1,000,000 baud, acted on only while idle:
//   hex digit "0".."9", "a".."f" = D: record 16384 ADC samples, one in 2^D of 25 MS/s, and send them back (as capture.sv);
//   any other byte k: the DAC goes to max(k, FLOOR) and the board echoes that code (as dac_vt.sv). FLOOR = 144 = +0.50 V.
// Every hex digit is below FLOOR, so a capture command can never move the DAC. The DAC starts at FLOOR.
module dac_vt_capture #(parameter logic [7:0] FLOOR = 8'd144) (
    input  logic       clk,         // 50 MHz
    input  logic [7:0] adc_d,
    output logic       adc_clk,
    output logic [7:0] dac_d = FLOOR,
    output logic       dac_clk,
    input  logic       uart_rx,
    output logic       uart_tx,
    output logic [4:0] led
);
    localparam N = 16384;
    logic       adc_clk_r = 0, new_sample = 0;
    logic [7:0] sample = 0;
    always_ff @(posedge clk) begin
        adc_clk_r  <= ~adc_clk_r;
        new_sample <= 0;
        if (adc_clk_r == 0) begin
            sample     <= adc_d;
            new_sample <= 1;
        end
    end
    assign adc_clk = adc_clk_r;
    assign dac_clk = ~clk;

    logic [7:0] rx_data, tx_data = 0;
    logic       rx_valid, tx_busy, tx_start = 0;
    uart_rx #(.CLKS_PER_BIT(50)) rx (.clk(clk), .rx(uart_rx), .data(rx_data), .valid(rx_valid));
    uart_tx #(.CLKS_PER_BIT(50)) tx (.clk(clk), .data(tx_data), .start(tx_start), .busy(tx_busy), .tx(uart_tx));

    logic [7:0]  mem [0:N-1];
    logic [7:0]  rd = 0;            // registered read on its own, so Yosys maps mem to block RAM (a mux before tx_data broke that)
    logic [13:0] addr = 0;
    typedef enum logic [1:0] {IDLE, RECORD, SEND} state_t;
    state_t      state = IDLE;
    logic [3:0]  D     = 0;
    logic [15:0] skip  = 0;
    wire         hex   = (rx_data >= "0" && rx_data <= "9") || (rx_data >= "a" && rx_data <= "f");
    wire  [7:0]  code  = rx_data < FLOOR ? FLOOR : rx_data;

    logic        sending = 0;       // SEND for at least one clock already, so rd holds mem[addr] for the current addr
    always_ff @(posedge clk) begin
        rd      <= mem[addr];
        sending <= state == SEND;
    end

    always_ff @(posedge clk) begin
        tx_start <= 0;
        case (state)
            IDLE:
                if (rx_valid && hex) begin
                    D     <= (rx_data <= "9") ? rx_data - "0" : rx_data - "a" + 10;
                    skip  <= 0;
                    addr  <= 0;
                    state <= RECORD;
                end else if (rx_valid) begin
                    dac_d    <= code;
                    tx_data  <= code;
                    tx_start <= 1;
                end
            RECORD:
                if (new_sample) begin
                    if (skip == 0) begin
                        mem[addr] <= sample;
                        addr  <= addr + 1;
                        skip  <= (16'd1 << D) - 1;
                        if (addr == N - 1)
                            state <= SEND;
                    end else
                        skip <= skip - 1;
                end
            SEND:
                if (sending && !tx_busy && !tx_start) begin
                    tx_data  <= rd;
                    tx_start <= 1;
                    addr     <= addr + 1;
                    if (addr == N - 1)
                        state <= IDLE;
                end
        endcase
    end
    assign led = {sample[7:5], state == SEND, state == RECORD};
endmodule
