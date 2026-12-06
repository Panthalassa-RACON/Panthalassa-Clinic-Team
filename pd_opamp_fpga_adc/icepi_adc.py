"""Icepi Zero running fpga/dac_vt_capture.sv over its FTDI port (Flash USB-C): open it with the DAC (VCO Vt) held at a code,
and read ADC records. Bytes are sometimes lost on the USB link (5 Dec), so a short record is read again."""
import time

import numpy as np
import serial
import serial.tools.list_ports

NA = 16384                                    # codes per record (capture.sv)


def open_icepi(serial_number, vt):
    """Open the board by its USB serial number, set the DAC to code vt and check the echo."""
    port = next(p.device for p in serial.tools.list_ports.comports() if (p.serial_number or "").startswith(serial_number))
    A = serial.Serial(port, 1_000_000, timeout=3, write_timeout=3)
    A.reset_input_buffer()
    A.write(bytes([vt]))
    if A.read(1) != bytes([vt]):
        raise RuntimeError("DAC code not echoed: is dac_vt_capture.bit loaded?")
    return A


def record(A, d, tries=10):
    """(codes, tries): one complete record of NA codes at 25 MS/s / 2**d, or (None, tries) after `tries` short ones."""
    for k in range(1, tries + 1):
        A.reset_input_buffer()
        A.write(b"%x" % d)
        a = np.frombuffer(A.read(NA), np.uint8)
        if a.size == NA:
            return a, k
        time.sleep(0.2)
    return None, tries
