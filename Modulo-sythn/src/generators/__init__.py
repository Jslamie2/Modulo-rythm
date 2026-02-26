"""
PolyTrig Synthesizer - Generators Module

Sound generators for drums, bass, chords, and sequencing.
"""

from .drum_generators import (
    DrumGenerator, KickGenerator, SnareGenerator, 
    HatGenerator, BassGenerator, ChordGenerator
)
from .sequencer import BeatSequencer

__all__ = [
    'DrumGenerator', 'KickGenerator', 'SnareGenerator',
    'HatGenerator', 'BassGenerator', 'ChordGenerator',
    'BeatSequencer'
]
