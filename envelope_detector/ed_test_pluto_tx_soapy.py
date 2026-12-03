#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Test A - Pluto tone for the envelope detector
# Author: JACON clinic team
# Description: Test A: 1.1 GHz tone from the Pluto into the envelope detector. Slider = TX level, checkbox = pulsed.
# GNU Radio version: 3.10.12.0

from PyQt5 import Qt
from gnuradio import qtgui
from PyQt5 import QtCore
from gnuradio import analog
from gnuradio import blocks
from gnuradio import gr
from gnuradio.filter import firdes
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
from gnuradio import soapy
import threading



class ed_test_pluto_tx_soapy(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Test A - Pluto tone for the envelope detector", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Test A - Pluto tone for the envelope detector")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "ed_test_pluto_tx_soapy")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)
        self.flowgraph_started = threading.Event()

        ##################################################
        # Variables
        ##################################################
        self.tx_level = tx_level = -89
        self.samp_rate = samp_rate = 2e6
        self.pulsed = pulsed = 0
        self.pulse_us = pulse_us = 100
        self.freq = freq = 1.1e9

        ##################################################
        # Blocks
        ##################################################

        self._tx_level_range = qtgui.Range(-89, 0, 1, -89, 200)
        self._tx_level_win = qtgui.RangeWidget(self._tx_level_range, self.set_tx_level, "TX level (dB)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._tx_level_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        _pulsed_check_box = Qt.QCheckBox("Pulsed")
        self._pulsed_choices = {True: 1, False: 0}
        self._pulsed_choices_inv = dict((v,k) for k,v in self._pulsed_choices.items())
        self._pulsed_callback = lambda i: Qt.QMetaObject.invokeMethod(_pulsed_check_box, "setChecked", Qt.Q_ARG("bool", self._pulsed_choices_inv[i]))
        self._pulsed_callback(self.pulsed)
        _pulsed_check_box.stateChanged.connect(lambda i: self.set_pulsed(self._pulsed_choices[bool(i)]))
        self.top_grid_layout.addWidget(_pulsed_check_box, 1, 0, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.tone = analog.sig_source_c(samp_rate, analog.GR_COS_WAVE, 100e3, 0.7, 0, 0)
        self.soapy_plutosdr_sink_0 = None
        dev = 'driver=plutosdr'
        stream_args = ''
        tune_args = ['']
        settings = ['']

        self.soapy_plutosdr_sink_0 = soapy.sink(dev, "fc32", 1, '',
                                  stream_args, tune_args, settings)
        self.soapy_plutosdr_sink_0.set_sample_rate(0, samp_rate)
        self.soapy_plutosdr_sink_0.set_bandwidth(0, 20000000)
        self.soapy_plutosdr_sink_0.set_frequency(0, (freq - 100e3))
        self.soapy_plutosdr_sink_0.set_gain(0, min(max((89 + tx_level), 0.0), 89.0))
        self.gate = analog.sig_source_f(samp_rate, analog.GR_SQR_WAVE, (1e6 / (2 * pulse_us)), pulsed, (1 - pulsed), 0)
        self.blocks_multiply_xx_0 = blocks.multiply_vcc(1)
        self.blocks_float_to_complex_0 = blocks.float_to_complex(1)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_multiply_xx_0, 1))
        self.connect((self.blocks_multiply_xx_0, 0), (self.soapy_plutosdr_sink_0, 0))
        self.connect((self.gate, 0), (self.blocks_float_to_complex_0, 0))
        self.connect((self.tone, 0), (self.blocks_multiply_xx_0, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "ed_test_pluto_tx_soapy")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_tx_level(self):
        return self.tx_level

    def set_tx_level(self, tx_level):
        self.tx_level = tx_level
        self.soapy_plutosdr_sink_0.set_gain(0, min(max((89 + self.tx_level), 0.0), 89.0))

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.tone.set_sampling_freq(self.samp_rate)
        self.gate.set_sampling_freq(self.samp_rate)
        self.soapy_plutosdr_sink_0.set_sample_rate(0, self.samp_rate)

    def get_pulsed(self):
        return self.pulsed

    def set_pulsed(self, pulsed):
        self.pulsed = pulsed
        self._pulsed_callback(self.pulsed)
        self.gate.set_amplitude(self.pulsed)
        self.gate.set_offset((1 - self.pulsed))

    def get_pulse_us(self):
        return self.pulse_us

    def set_pulse_us(self, pulse_us):
        self.pulse_us = pulse_us
        self.gate.set_frequency((1e6 / (2 * self.pulse_us)))

    def get_freq(self):
        return self.freq

    def set_freq(self, freq):
        self.freq = freq
        self.soapy_plutosdr_sink_0.set_frequency(0, (self.freq - 100e3))




def main(top_block_cls=ed_test_pluto_tx_soapy, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()
    tb.flowgraph_started.set()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
