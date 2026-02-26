"""
polytrig_synth/synthesizer.py

Main synthesizer interface combining all components.
"""

import numpy as np
from pathlib import Path
from typing import Optional, Union, List
import json

from core.polynomial_engine import Polynomial, ModuloTrigEngine
from generators.sequencer import BeatSequencer
from generators.drum_generators import (
    KickGenerator, SnareGenerator, HatGenerator
)
from effects.lofi_effects import LofiEffectChain
from inputer.audio_export import AudioExporter



class PolyTrigSynthesizer:
    """
    Main synthesizer interface for polynomial-based sound generation.

    Usage:
        synth = PolyTrigSynthesizer()

        # Method 1: Generate beat from polynomial
        poly = Polynomial([[4, 4], [3, 5], [2, 3]])
        beat = synth.generate_beat(poly, bpm=85, pattern='chill')

        # Method 2: Quick generate from string
        beat = synth.quick_beat("4x^4 + 3x^5 + 2x^3", bpm=90)

        # Export
        synth.export(beat, "my_beat.wav")
    """

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.sequencer = BeatSequencer(sample_rate=sample_rate)
        self.exporter = AudioExporter(sample_rate=sample_rate)
        self.effects = LofiEffectChain(sample_rate=sample_rate)

    def generate_beat(self,
                     polynomial: Union[Polynomial, str, List],
                     bpm: float = 85,
                     pattern: str = 'chill',
                     length_bars: int = 4,
                     key: str = 'A',
                     scale: str = 'minor',
                     apply_effects: bool = True) -> np.ndarray:
        """
        Generate complete beat from polynomial.

        Args:
            polynomial: Polynomial equation (Polynomial object, string, or list)
            bpm: Tempo (60-150 recommended for lofi)
            pattern: 'boom_bap', 'chill', 'jazzy', 'minimal', 'trap'
            length_bars: Number of bars to generate
            key: Musical key (A, Bb, B, C, etc.)
            scale: 'major', 'minor', 'dorian', etc.
            apply_effects: Apply lofi effects chain

        Returns:
            numpy array of audio samples (-1.0 to 1.0)
        """
        # Parse polynomial if needed
        if not isinstance(polynomial, Polynomial):
            polynomial = Polynomial(polynomial)

        # Set BPM
        self.sequencer.set_bpm(bpm)

        # Generate beat
        audio = self.sequencer.generate_beat(
            polynomial=polynomial,
            pattern_name=pattern,
            length_bars=length_bars,
            key=key,
            scale=scale
        )

        return audio

    def quick_beat(self, polynomial_str: str, **kwargs) -> np.ndarray:
        """
        Quick beat generation from string equation.

        Example:
            synth.quick_beat("4x^4 + 3x^5 + 2x^3", bpm=90)
        """
        return self.generate_beat(polynomial_str, **kwargs)

    def generate_drone(self,
                      polynomial: Union[Polynomial, str, List],
                      frequency: float = 110,
                      duration: float = 10.0,
                      evolution: float = 0.5) -> np.ndarray:
        """
        Generate evolving drone/texture.

        Args:
            polynomial: Polynomial for texture character
            frequency: Base frequency
            duration: Length in seconds
            evolution: How much the sound changes over time (0-1)
        """
        if not isinstance(polynomial, Polynomial):
            polynomial = Polynomial(polynomial)

        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        engine = ModuloTrigEngine(self.sample_rate)

        # Generate with slow evolution
        audio = np.zeros(num_samples)

        # Evolve polynomial parameters over time
        chars = polynomial.get_characteristics()

        for i in range(0, num_samples, 1024):  # Process in chunks
            chunk_end = min(i + 1024, num_samples)
            chunk_t = t[i:chunk_end]

            # Slowly modulate frequency
            time_factor = i / num_samples
            mod_freq = frequency * (1 + evolution * np.sin(2 * np.pi * 0.1 * time_factor))

            chunk = engine.generate_sine_modulo(
                frequency=mod_freq,
                duration=len(chunk_t) / self.sample_rate,
                polynomial=polynomial,
                n_harmonics=8 + int(evolution * 8),
                base_strength=0.3 + evolution * 0.4
            )

            audio[i:chunk_end] = chunk

        # Apply effects
        audio = self.effects.process(audio, bit_crush=6)

        return audio

    def generate_sfx(self,
                    polynomial: Union[Polynomial, str, List],
                    sound_type: str = 'impact',
                    duration: float = 1.0) -> np.ndarray:
        """
        Generate sound effects for games.

        Args:
            polynomial: Polynomial for sound character
            sound_type: 'impact', 'laser', 'powerup', 'explosion'
            duration: Length in seconds
        """
        if not isinstance(polynomial, Polynomial):
            polynomial = Polynomial(polynomial)

        if sound_type == 'impact':
            return self._gen_impact(polynomial, duration)
        elif sound_type == 'laser':
            return self._gen_laser(polynomial, duration)
        elif sound_type == 'powerup':
            return self._gen_powerup(polynomial, duration)
        elif sound_type == 'explosion':
            return self._gen_explosion(polynomial, duration)
        else:
            raise ValueError(f"Unknown sound type: {sound_type}")

    def _gen_impact(self, poly: Polynomial, duration: float) -> np.ndarray:
        """Generate impact sound"""
        kick_gen = KickGenerator(self.sample_rate)
        return kick_gen.generate(poly, duration=duration, punch=1.0)

    def _gen_laser(self, poly: Polynomial, duration: float) -> np.ndarray:
        """Generate laser sound"""
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        # Frequency sweep down
        freq_start = 2000
        freq_end = 200
        freq = freq_start * (freq_end / freq_start) ** (t / duration)

        engine = ModuloTrigEngine(self.sample_rate)
        return engine.generate_sine_modulo(freq.mean(), duration, poly, 
                                          n_harmonics=4, base_strength=0.2)

    def _gen_powerup(self, poly: Polynomial, duration: float) -> np.ndarray:
        """Generate powerup sound"""
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        # Frequency sweep up
        freq_start = 200
        freq_end = 1000
        freq = freq_start * (freq_end / freq_start) ** (t / duration)

        engine = ModuloTrigEngine(self.sample_rate)
        return engine.generate_sine_modulo(freq.mean(), duration, poly,
                                          n_harmonics=8, base_strength=0.6)

    def _gen_explosion(self, poly: Polynomial, duration: float) -> np.ndarray:
        """Generate explosion sound"""
        num_samples = int(self.sample_rate * duration)

        # Noise with polynomial filtering
        noise = np.random.randn(num_samples)

        # Envelope
        t = np.arange(num_samples) / self.sample_rate
        env = np.exp(-t / 0.3)

        return noise * env * 0.8

    def export(self, audio: np.ndarray, 
              filename: Union[str, Path],
              format: str = 'wav',
              **kwargs) -> Path:
        """
        Export audio to file.

        Args:
            audio: Audio data
            filename: Output path
            format: 'wav', 'raw', 'unity', 'unreal', 'godot'
            **kwargs: Additional export options
        """
        filename = Path(filename)

        if format == 'wav':
            return self.exporter.export_wav(audio, filename, **kwargs)
        elif format == 'raw':
            return self.exporter.export_raw_pcm(audio, filename, **kwargs)
        elif format == 'unity':
            return self.exporter.export_for_unity(audio, filename)
        elif format == 'unreal':
            return self.exporter.export_for_unreal(audio, filename)
        elif format == 'godot':
            return self.exporter.export_for_godot(audio, filename)
        else:
            raise ValueError(f"Unknown format: {format}")

    def analyze_polynomial(self, polynomial: Union[Polynomial, str, List]) -> dict:
        """
        Analyze polynomial and predict sound characteristics.

        Returns dict with:
        - complexity: Number of terms
        - brightness: High frequency content
        - warmth: Low frequency emphasis
        - aggression: Overall intensity
        - recommended_bpm: Suggested tempo
        - recommended_pattern: Suggested drum pattern
        """
        if not isinstance(polynomial, Polynomial):
            polynomial = Polynomial(polynomial)

        chars = polynomial.get_characteristics()

        # Recommendations based on characteristics
        if chars['brightness'] > 5:
            recommended_bpm = 90 + int(chars['aggression'])
            recommended_pattern = 'trap'
        elif chars['warmth'] > 0.7:
            recommended_bpm = 70 + int(chars['complexity'] * 2)
            recommended_pattern = 'chill'
        else:
            recommended_bpm = 85
            recommended_pattern = 'boom_bap'

        return {
            **chars,
            'recommended_bpm': recommended_bpm,
            'recommended_pattern': recommended_pattern,
            'equation_str': str(polynomial)
        }

    def save_preset(self, polynomial: Union[Polynomial, str, List],
                   name: str,
                   metadata: Optional[dict] = None):
        """Save polynomial as preset"""
        if not isinstance(polynomial, Polynomial):
            polynomial = Polynomial(polynomial)

        preset = {
            'name': name,
            'polynomial': polynomial.to_dict(),
            'characteristics': self.analyze_polynomial(polynomial),
            'metadata': metadata or {}
        }

        preset_path = Path(__file__).parent / 'resources' / 'presets' / f'{name}.json'
        preset_path.parent.mkdir(parents=True, exist_ok=True)

        with open(preset_path, 'w') as f:
            json.dump(preset, f, indent=2)

    def load_preset(self, name: str) -> Polynomial:
        """Load polynomial preset"""
        preset_path = Path(__file__).parent / 'resources' / 'presets' / f'{name}.json'

        with open(preset_path, 'r') as f:
            preset = json.load(f)

        return Polynomial(preset['polynomial'])
