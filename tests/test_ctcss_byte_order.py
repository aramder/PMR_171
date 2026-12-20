"""
The order of the two CTCSS bytes in a channel packet (0x40 write, 0x41 read): TX first, then RX.

The frames come from tests/test_configs/Results/11_complete_ctcss_validation_readback_uploade.spm, a capture of the
factory software writing the test 11 channels. No radio needed.
"""

import os
import re
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from pmr_171_cps.radio.pmr171_uart import build_channel_packet, parse_channel_packet, parse_packet

CAPTURE = os.path.join(os.path.dirname(__file__), 'test_configs', 'Results',
                       '11_complete_ctcss_validation_readback_uploade.spm')

# channel: (TX Hz, RX Hz), as the factory software and the test 11 file have them
EXPECTED = {
    20: (100.0, 131.8),
    21: (123.0, 146.2),
    22: (67.0, 254.1),
    25: (100.0, None),
    26: (123.0, None),
    27: (None, 100.0),
    28: (None, 131.8),
}


def factory_frames():
    with open(CAPTURE, 'rb') as f:
        raw = f.read()
    frames = {}
    for m in re.finditer(rb'\xa5{4}\x1d\x40.{28}', raw, re.S):
        command, payload, crc_ok = parse_packet(m.group())
        if crc_ok:
            frames[int.from_bytes(payload[:2], 'big')] = (m.group(), payload)
    return frames


@pytest.mark.parametrize('index', sorted(EXPECTED))
def test_tx_tone_comes_first(index):
    frame, payload = factory_frames()[index]
    channel = parse_channel_packet(payload)
    assert (channel.tx_ctcss_hz, channel.rx_ctcss_hz) == EXPECTED[index]
    assert build_channel_packet(channel) == frame
