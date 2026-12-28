"""Fuente persistente de ráfagas 802.11g con gr-ieee802-11.

Solo usa la cadena de transmisión. La cadena de recepción de
wifi_phy_hier no hace falta para generar el banco y, en una corrida
larga, puede atascar el flujo.
"""

from __future__ import annotations

import time

import numpy as np
import pmt
from gnuradio import blocks
from gnuradio import digital
from gnuradio import fft
from gnuradio import gr

import ieee802_11

MAC_OVERHEAD = 28
QPSK_1_2 = 2

OCCUPIED_CARRIERS = (
    list(range(-26, -21))
    + list(range(-20, -7))
    + list(range(-6, 0))
    + list(range(1, 7))
    + list(range(8, 21))
    + list(range(22, 27)),
)
PILOT_CARRIERS = ((-21, -7, 7, 21),)
PILOT_SYMBOLS = (
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (1, 1, 1, -1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
    (-1, -1, -1, 1),
)
SYNC_WORDS = (
    (
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0,
    ),
    (
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (-1.4719601443879746 - 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        (1.4719601443879746 + 1.4719601443879746j), 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0,
    ),
    (
        0, 0j, 0, 0j, 0, 0j, -1, 1j, -1, 1j, -1, 1j, -1, -1j, 1, 1j,
        1, -1j, -1, 1j, 1, 1j, 1, 1j, 1, 1j, -1, (-0 - 1j), 1, -1j, -1, 1j,
        0, -1j, 1, (-0 - 1j), 1, -1j, 1, 1j, -1, -1j, 1, (-0 - 1j), -1, 1j,
        1, 1j, 1, 1j, 1, 1j, -1, -1j, 1, 1j, 1, -1j, -1, 0j, 0, 0j, 0, 0j,
    ),
    (
        0, 0, 0, 0, 0, 0, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1,
        1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1, 1, 1, 1,
        0, 1, -1, -1, 1, 1, -1, 1, -1, 1, -1, -1, -1, -1, -1, 1,
        1, -1, -1, 1, -1, 1, -1, 1, 1, 1, 1, 0, 0, 0, 0, 0,
    ),
)


class WifiBurstSource:
    def __init__(self, bandwidth=20e6, frequency=2437e6):
        self.bandwidth = bandwidth
        self.frequency = frequency
        self._start_flowgraph()

    def _start_flowgraph(self) -> None:
        self.tb = gr.top_block("wifi_burst_source")
        header_formatter = ieee802_11.signal_field()
        self.mac = ieee802_11.mac(
            [0x23, 0x23, 0x23, 0x23, 0x23, 0x23],
            [0x42, 0x42, 0x42, 0x42, 0x42, 0x42],
            [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF],
        )
        self.mapper = ieee802_11.mapper(ieee802_11.QPSK_1_2, False)
        self.header = digital.packet_headergenerator_bb(
            header_formatter.formatter(), "packet_len"
        )
        self.header_symbols = digital.chunks_to_symbols_bc([-1, 1], 1)
        self.header_symbols.set_min_output_buffer(415488)
        self.payload_symbols = ieee802_11.chunks_to_symbols()
        self.payload_symbols.set_min_output_buffer(207744)
        self.mux = blocks.tagged_stream_mux(gr.sizeof_gr_complex, "packet_len", 1)
        self.mux.set_min_output_buffer(207744)
        self.allocator = digital.ofdm_carrier_allocator_cvc(
            64,
            OCCUPIED_CARRIERS,
            PILOT_CARRIERS,
            PILOT_SYMBOLS,
            SYNC_WORDS,
            "packet_len",
            True,
        )
        self.allocator.set_min_output_buffer(207744)
        self.ifft = fft.fft_vcc(64, False, tuple([1 / 52 ** 0.5] * 64), True, 1)
        self.ifft.set_min_output_buffer(2077440)
        self.prefixer = digital.ofdm_cyclic_prefixer(64, 64 + 16, 2, "packet_len")
        self.prefixer.set_min_output_buffer(2077440)
        self.sink = blocks.vector_sink_c()

        self.tb.msg_connect((self.mac, "phy out"), (self.mapper, "in"))
        self.tb.connect((self.mapper, 0), (self.header, 0))
        self.tb.connect((self.mapper, 0), (self.payload_symbols, 0))
        self.tb.connect((self.header, 0), (self.header_symbols, 0))
        self.tb.connect((self.header_symbols, 0), (self.mux, 0))
        self.tb.connect((self.payload_symbols, 0), (self.mux, 1))
        self.tb.connect((self.mux, 0), (self.allocator, 0))
        self.tb.connect((self.allocator, 0), (self.ifft, 0))
        self.tb.connect((self.ifft, 0), (self.prefixer, 0))
        self.tb.connect((self.prefixer, 0), (self.sink, 0))
        self.tb.start()
        time.sleep(0.05)

    def close(self) -> None:
        self.tb.stop()
        self.tb.wait()

    def restart(self) -> None:
        self.close()
        self._start_flowgraph()

    def samples_for_psdu(self, psdu_bytes: int) -> int:
        return int(ieee802_11.payload_to_samples(psdu_bytes - MAC_OVERHEAD, QPSK_1_2))

    def _post_payload(self, payload: np.ndarray) -> None:
        app_bytes = int(payload.size)
        blob = pmt.init_u8vector(app_bytes, payload.astype(np.uint8).tolist())
        msg = pmt.cons(pmt.PMT_NIL, blob)
        self.mac.to_basic_block()._post(pmt.intern("app in"), msg)

    def _wait_burst(self, expected: int, timeout_s: float) -> np.ndarray | None:
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            data = self.sink.data()
            if len(data) >= expected:
                burst = np.asarray(data[:expected], dtype=np.complex64)
                self.sink.reset()
                return burst
            time.sleep(0.0005)
        return None

    def generate(self, psdu_bytes: int, payload: np.ndarray, timeout_s: float = 15.0) -> np.ndarray:
        app_bytes = psdu_bytes - MAC_OVERHEAD
        if payload.size != app_bytes:
            raise ValueError("la carga de aplicación no coincide con la PSDU")
        expected = self.samples_for_psdu(psdu_bytes)

        for attempt in range(3):
            self.sink.reset()
            self._post_payload(payload)
            burst = self._wait_burst(expected, timeout_s)
            if burst is not None:
                if burst.size != expected:
                    raise RuntimeError(
                        f"la ráfaga salió con {burst.size} muestras y se esperaban {expected}"
                    )
                return burst
            # Si el transmisor se atasca, se reinicia y se reintenta la misma trama.
            self.restart()

        raise TimeoutError(
            f"no salieron {expected} muestras I/Q para PSDU {psdu_bytes}"
        )
