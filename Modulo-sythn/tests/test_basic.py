"""
tests/test_basic.py

Basic unit tests for PolyTrig Synthesizer.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import numpy as np
import pytest

from core.polynomial_engine import Polynomial, ModuloTrigEngine
from synthesizer import PolyTrigSynthesizer


def test_polynomial_parsing():
    """Test polynomial parsing from string"""
    poly = Polynomial("4x^4 + 3x^5 + 2x^3")
    assert len(poly.terms) == 3
    assert poly.terms[0].coefficient == 4
    assert poly.terms[0].power == 4


def test_polynomial_list():
    """Test polynomial from list"""
    poly = Polynomial([[4, 4], [3, 5], [2, 3]])
    assert len(poly.terms) == 3


def test_polynomial_integral():
    """Test polynomial integral calculation"""
    poly = Polynomial([[4, 4]])  # 4x^4
    # Integral: 4/5 x^5
    assert len(poly.integral_terms) == 1
    assert abs(poly.integral_terms[0].coefficient - 0.8) < 0.01
    assert poly.integral_terms[0].power == 5


def test_modulo_engine():
    """Test modulo synthesis engine"""
    engine = ModuloTrigEngine(sample_rate=44100)

    poly = Polynomial([[2, 2]])
    audio = engine.generate_sine_modulo(440, 0.1, poly)

    assert len(audio) == int(44100 * 0.1)
    assert np.max(np.abs(audio)) <= 1.0


def test_synthesizer_basic():
    """Test main synthesizer"""
    synth = PolyTrigSynthesizer()

    audio = synth.quick_beat("2x^2", bpm=80, length_bars=1)

    assert len(audio) > 0
    assert np.max(np.abs(audio)) <= 1.0


def test_analyze_polynomial():
    """Test polynomial analysis"""
    synth = PolyTrigSynthesizer()

    analysis = synth.analyze_polynomial("4x^4 + 3x^5")

    assert 'complexity' in analysis
    assert 'brightness' in analysis
    assert 'recommended_bpm' in analysis


def test_export_wav(tmp_path):
    """Test WAV export"""
    synth = PolyTrigSynthesizer()

    audio = synth.quick_beat("2x^2", length_bars=1)
    output_file = tmp_path / "test.wav"

    synth.export(audio, output_file)

    assert output_file.exists()
    assert output_file.stat().st_size > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
