"""
PolyTrig Synthesizer

A polynomial-based modulo-trigonometry synthesizer for lofi beats and game audio.

Usage:
    from polytrig_synth import PolyTrigSynthesizer

    synth = PolyTrigSynthesizer()
    audio = synth.quick_beat("4x^4 + 3x^5 + 2x^3", bpm=85)
    synth.export(audio, "beat.wav")
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from .synthesizer import PolyTrigSynthesizer
from .core.polynomial_engine import Polynomial

__all__ = ['PolyTrigSynthesizer', 'Polynomial']
