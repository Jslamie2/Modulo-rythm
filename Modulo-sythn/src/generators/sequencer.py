"""
polytrig_synth/generators/sequencer.py

Pattern sequencer for creating complete beats from polynomials.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from core.polynomial_engine import Polynomial
from generators.drum_generators import (
    KickGenerator, SnareGenerator, HatGenerator, 
    BassGenerator, ChordGenerator
)
from effects.lofi_effects import LofiEffectChain


class BeatSequencer:
    """
    Sequencer that generates complete lofi beats from polynomial equations.
    """

    def __init__(self, bpm: float = 85, sample_rate: int = 44100):
        self.bpm = bpm
        self.sample_rate = sample_rate
        self.beat_duration = 60.0 / bpm

        # Initialize generators
        self.kick_gen = KickGenerator(sample_rate)
        self.snare_gen = SnareGenerator(sample_rate)
        self.hat_gen = HatGenerator(sample_rate)
        self.bass_gen = BassGenerator(sample_rate)
        self.chord_gen = ChordGenerator(sample_rate)
        self.effects = LofiEffectChain(sample_rate)

        # Pattern templates (16th note grid)
        self.patterns = {
            'boom_bap': {
                'kick':  [1,0,0,0, 0,0,1,0, 1,0,0,0, 0,0,1,0],
                'snare': [0,0,0,0, 1,0,0,0, 0,0,0,0, 1,0,0,0],
                'hat':   [0,0,1,0, 0,0,1,0, 0,0,1,0, 0,0,1,0],
            },
            'chill': {
                'kick':  [1,0,0,0, 0,0,0,0, 1,0,0,1, 0,0,0,0],
                'snare': [0,0,0,0, 0,0,1,0, 0,0,0,0, 0,0,1,0],
                'hat':   [1,1,1,1, 1,1,1,1, 1,1,1,1, 1,1,1,1],
            },
            'jazzy': {
                'kick':  [1,0,0,1, 0,0,1,0, 1,0,0,1, 0,0,1,0],
                'snare': [0,0,0,0, 1,0,0,1, 0,0,0,0, 1,0,0,1],
                'hat':   [1,0,1,0, 1,0,1,0, 1,0,1,0, 1,0,1,1],
            },
            'minimal': {
                'kick':  [1,0,0,0, 0,0,0,0, 1,0,0,0, 0,0,0,0],
                'snare': [0,0,0,0, 0,0,0,0, 0,0,0,0, 1,0,0,0],
                'hat':   [0,0,1,0, 0,0,1,0, 0,0,1,0, 0,0,1,0],
            },
            'trap': {
                'kick':  [1,0,0,0, 1,0,0,0, 1,0,0,0, 1,0,0,0],
                'snare': [0,0,0,0, 0,0,0,0, 1,0,0,0, 0,0,0,0],
                'hat':   [1,1,1,1, 1,1,1,1, 1,1,1,1, 1,1,1,1],
            }
        }

    def generate_beat(self, 
                     polynomial: Polynomial,
                     pattern_name: str = 'chill',
                     length_bars: int = 4,
                     key: str = 'A',
                     scale: str = 'minor') -> np.ndarray:
        """
        Generate complete beat from polynomial.

        Args:
            polynomial: Polynomial equation for sonic character
            pattern_name: Drum pattern style
            length_bars: Number of bars to generate
            key: Musical key (A, Bb, B, C, etc.)
            scale: Scale type (major, minor, dorian, etc.)
        """
        total_duration = length_bars * 4 * self.beat_duration
        total_samples = int(self.sample_rate * total_duration)

        # Initialize tracks
        kick_track = np.zeros(total_samples)
        snare_track = np.zeros(total_samples)
        hat_track = np.zeros(total_samples)
        bass_track = np.zeros(total_samples)
        chord_track = np.zeros(total_samples)

        # Get pattern
        pattern = self.patterns.get(pattern_name, self.patterns['chill'])

        # Generate per step (16th notes)
        step_duration = self.beat_duration / 4
        samples_per_step = int(self.sample_rate * step_duration)

        # Bass line notes (walking bass based on key)
        bass_notes = self._generate_bass_line(key, scale, length_bars)

        kick_hit_count = 0

        for step in range(length_bars * 16):
            start_idx = step * samples_per_step
            end_idx = min((step + 1) * samples_per_step, total_samples)

            if start_idx >= total_samples:
                break

            step_t = np.arange(end_idx - start_idx) / self.sample_rate
            step_in_pattern = step % 16

            # Kick with variation
            if pattern['kick'][step_in_pattern]:
                kick = self.kick_gen.generate(
                    polynomial, 
                    hit_number=kick_hit_count,
                    duration=step_duration * 2
                )
                kick_track[start_idx:end_idx] = kick[:end_idx-start_idx]
                kick_hit_count += 1

            # Snare with variation
            if pattern['snare'][step_in_pattern]:
                snare = self.snare_gen.generate(
                    polynomial,
                    hit_number=step,
                    duration=step_duration * 2
                )
                snare_track[start_idx:end_idx] = snare[:end_idx-start_idx]

            # Hi-hats
            if pattern['hat'][step_in_pattern]:
                hat = self.hat_gen.generate(
                    polynomial,
                    open_hat=(step % 8 == 7),  # Open hat on off-beats
                    duration=step_duration * 2
                )
                hat_track[start_idx:end_idx] = hat[:end_idx-start_idx]

            # Bass
            bass_note = bass_notes[step]
            if bass_note > 0:
                freq = self._note_to_freq(bass_note)
                bass = self.bass_gen.generate(
                    frequency=freq,
                    polynomial=polynomial,
                    duration=step_duration * 2,
                    groove=0.6
                )
                bass_track[start_idx:end_idx] = bass[:end_idx-start_idx]

            # Chords (every beat)
            if step % 4 == 0:
                chord_root = self._get_chord_for_step(step, key, scale)
                freq = self._note_to_freq(chord_root)
                chord = self.chord_gen.generate(
                    root_freq=freq,
                    polynomial=polynomial,
                    duration=self.beat_duration * 2,
                    jazziness=0.4
                )
                # Apply to chord track (longer duration)
                chord_end = min(start_idx + int(self.sample_rate * self.beat_duration * 2), total_samples)
                chord_track[start_idx:chord_end] = chord[:chord_end-start_idx]

        # Mix tracks with levels from polynomial
        chars = polynomial.get_characteristics()

        # Dynamic mixing based on polynomial character
        kick_level = 0.9
        snare_level = 0.7
        hat_level = 0.4 + (chars['brightness'] / 20)  # Brighter = more hats
        bass_level = 0.8
        chord_level = 0.5

        mix = (kick_track * kick_level + 
               snare_track * snare_level + 
               hat_track * hat_level + 
               bass_track * bass_level +
               chord_track * chord_level)

        # Normalize before effects
        max_val = np.max(np.abs(mix))
        if max_val > 0:
            mix = mix / max_val * 0.9

        # Apply lofi effects
        mix = self.effects.process(mix)

        # Final normalize
        mix = mix / np.max(np.abs(mix)) * 0.95

        return mix

    def _generate_bass_line(self, key: str, scale: str, bars: int) -> List[int]:
        """Generate walking bass line MIDI notes"""
        # Root notes for keys (MIDI note numbers)
        key_roots = {
            'C': 36, 'C#': 37, 'Db': 37, 'D': 38, 'D#': 39, 'Eb': 39,
            'E': 40, 'F': 41, 'F#': 42, 'Gb': 42, 'G': 43, 'G#': 44,
            'Ab': 44, 'A': 45, 'A#': 46, 'Bb': 46, 'B': 47
        }

        root = key_roots.get(key, 45)  # Default to A

        # Scale intervals
        scales = {
            'major': [0, 2, 4, 5, 7, 9, 11],
            'minor': [0, 2, 3, 5, 7, 8, 10],
            'dorian': [0, 2, 3, 5, 7, 9, 10],
            'phrygian': [0, 1, 3, 5, 7, 8, 10],
            'lydian': [0, 2, 4, 6, 7, 9, 11],
            'mixolydian': [0, 2, 4, 5, 7, 9, 10],
        }

        intervals = scales.get(scale, scales['minor'])

        # Generate walking pattern
        bass_line = []
        for bar in range(bars):
            for step in range(16):
                if step % 4 == 0:  # Quarter notes
                    # Root
                    note = root
                elif step % 4 == 2:  # Third beat
                    # Fifth or octave
                    note = root + 7
                else:
                    # Passing tones
                    note = 0  # Rest

                bass_line.append(note)

        return bass_line

    def _get_chord_for_step(self, step: int, key: str, scale: str) -> int:
        """Get chord root for step"""
        key_roots = {
            'C': 48, 'C#': 49, 'Db': 49, 'D': 50, 'D#': 51, 'Eb': 51,
            'E': 52, 'F': 53, 'F#': 54, 'Gb': 54, 'G': 55, 'G#': 56,
            'Ab': 56, 'A': 57, 'A#': 58, 'Bb': 58, 'B': 59
        }

        root = key_roots.get(key, 57)

        # Simple progression: i - iv - VII - III for minor
        progression = [0, 5, 10, 3]  # Semitones from root
        chord_idx = (step // 16) % len(progression)

        return root + progression[chord_idx]

    def _note_to_freq(self, midi_note: int) -> float:
        """Convert MIDI note to frequency"""
        return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))

    def set_bpm(self, bpm: float):
        """Change tempo"""
        self.bpm = bpm
        self.beat_duration = 60.0 / bpm
