from air_strings.config import Config
from air_strings.core.geometry import segments_cross
from air_strings.instrument.instrument import Instrument


def test_segments_cross():
    assert segments_cross((5, -5), (5, 5), (0, 0), (10, 0))
    assert not segments_cross((15, -5), (15, 5), (0, 0), (10, 0))


def test_oldest_string_is_dropped():
    instrument = Instrument(Config(max_strings=1))
    instrument.add_string((0, 0), (100, 0), 1280, 0.0)
    instrument.add_string((0, 0), (200, 0), 1280, 1.0)
    assert [s.b for s in instrument.strings] == [(200, 0)]
