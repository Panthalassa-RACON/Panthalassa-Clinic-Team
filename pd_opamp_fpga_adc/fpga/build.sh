#!/usr/bin/env bash
# Build (and with "load", load into SRAM) one of our FPGA designs, in WSL, against Jason Gallicchio's repository, which is
# only read: his uart.sv and icepi_adda.lpf, and his oss-cad-suite. Outputs go to ~/clinic_fpga_build, not into Dropbox.
#   bash build.sh dac_dc [load]      (board attached to WSL first: usbipd attach --wsl --busid <bus>)
set -e
J=~/icepi-zero-dac-adc; V=$J/src/verilog; B=~/clinic_fpga_build
source $J/tools/oss-cad-suite/environment
mkdir -p $B && cp "$(dirname "$0")/$1.sv" $B/ && cd $B
yosys -q -p "synth_ecp5 -top $1 -json $1.json" $1.sv $V/uart.sv
nextpnr-ecp5 --25k --package CABGA256 --speed 6 --json $1.json --lpf $V/icepi_adda.lpf --textcfg $1.config 2> $1.pnr.log \
    || { tail -20 $1.pnr.log; exit 1; }
grep -E "Max frequency for clock" $1.pnr.log | tail -n 1
ecppack --compress $1.config $1.bit
[ "$2" = load ] && openFPGALoader -b icepi-zero $1.bit
echo built $B/$1.bit
