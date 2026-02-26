"""
polytrig_synth/generators/drum_generators.py

Polynomial-driven drum synthesizers for lofi beats and game audio.
"""

import numpy as np
from scipy import signal
from typing import Optional
from core.polynomial_engine import Polynomial, ModuloTrigEngine


class DrumGenerator:
    """Base class for polynomial-driven drum synthesis"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.engine = ModuloTrigEngine(sample_rate)

    def _apply_envelope(self, audio: np.ndarray, attack: float, 
                       decay: float, sustain: float = 0.0, 
                       release: float = 0.0) -> np.ndarray:
        """Apply ADSR envelope"""
        total_samples = len(audio)
        attack_samples = int(attack * self.sample_rate)
        decay_samples = int(decay * self.sample_rate)
        release_samples = int(release * self.sample_rate)
        sustain_samples = total_samples - attack_samples - decay_samples - release_samples

        envelope = np.zeros(total_samples)

        # Attack
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)

        # Decay
        if decay_samples > 0:
            envelope[attack_samples:attack_samples+decay_samples] =                 np.linspace(1, sustain, decay_samples)

        # Sustain
        if sustain_samples > 0:
            envelope[attack_samples+decay_samples:-release_samples if release_samples > 0 else None] = sustain

        # Release
        if release_samples > 0:
            envelope[-release_samples:] = np.linspace(sustain, 0, release_samples)

        return audio * envelope


class KickGenerator(DrumGenerator):
    """Polynomial-driven kick drum with variation"""

    def generate(self, polynomial: Polynomial, hit_number: int = 0,
                duration: float = 0.5, punch: float = 0.8) -> np.ndarray:
        """
        Generate kick drum with polynomial-driven variation.

        Args:
            polynomial: Polynomial equation for character
            hit_number: Which hit in sequence (for variation)
            duration: Length in seconds
            punch: Punchiness 0-1
        """
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        chars = polynomial.get_characteristics()

        # Frequency sweep (pitch drop)
        base_freq = 120 + (hit_number * 10) % 60
        freq_var = (chars['total_coefficient_sum'] % 30) - 15
        freq_start = base_freq + freq_var
        freq_end = 40

        # Exponential sweep
        freq = freq_start * (freq_end / freq_start) ** (t / 0.15)
        freq = np.clip(freq, freq_end, freq_start)

        # Generate body using modulo-trig
        body = self.engine.generate_sine_modulo(
            frequency=freq.mean(),
            duration=duration,
            polynomial=polynomial,
            n_harmonics=4,
            base_strength=0.3
        )

        # Add click from high frequencies
        click_freq = 2000 + (chars['total_power_sum'] * 50) % 2000
        click = np.sin(2 * np.pi * click_freq * t) * np.exp(-t * 60)

        # Mix
        mix = body * punch + click * (1 - punch) * 0.3

        # Envelope with polynomial-driven decay
        decay_time = 0.1 + (chars['max_power'] % 10) / 100
        envelope = np.exp(-t / decay_time)
        envelope[t > 0.3] = 0

        return mix * envelope


class SnareGenerator(DrumGenerator):
    """Polynomial-driven snare drum"""

    def generate(self, polynomial: Polynomial, hit_number: int = 0,
                duration: float = 0.3, snap: float = 0.6) -> np.ndarray:
        """Generate snare with polynomial character"""
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        chars = polynomial.get_characteristics()

        # Tone component (body)
        tone_freq = 180 + (hit_number * 20) % 100
        tone = self.engine.generate_sine_modulo(
            frequency=tone_freq,
            duration=duration,
            polynomial=polynomial,
            n_harmonics=6,
            base_strength=0.4
        )

        # Noise component (snares)
        noise = np.random.normal(0, 1, num_samples)

        # Filter noise based on polynomial brightness
        cutoff = 2000 + chars['brightness'] * 500
        b, a = signal.butter(2, cutoff / (self.sample_rate / 2), 'high')
        filtered_noise = signal.filtfilt(b, a, noise)

        # Mix tone and noise
        mix = snap * tone + (1 - snap) * filtered_noise

        # Envelope
        decay = 0.05 + (chars['aggression'] % 20) / 200
        envelope = np.exp(-t / decay)

        return mix * envelope


class HatGenerator(DrumGenerator):
    """Polynomial-driven hi-hat"""

    def generate(self, polynomial: Polynomial, open_hat: bool = False,
                duration: Optional[float] = None) -> np.ndarray:
        """Generate hi-hat"""
        chars = polynomial.get_characteristics()

        if duration is None:
            duration = 0.4 if open_hat else 0.05

        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        # High frequency content
        base_freq = 8000 + chars['brightness'] * 1000

        # Metallic sound from multiple frequencies
        wave = np.zeros(num_samples)
        for i in range(3):
            freq = base_freq * (1 + i * 0.5)
            phase = (t * freq) % 1.0
            wave += np.sin(2 * np.pi * phase) / (i + 1)

        # Highpass for crispness
        b, a = signal.butter(2, 0.1, 'high')
        wave = signal.filtfilt(b, a, wave)

        # Envelope
        decay = 0.3 if open_hat else 0.02
        envelope = np.exp(-t / decay)

        return wave * envelope * 0.5


class BassGenerator(DrumGenerator):
    """Polynomial-driven bass synthesizer"""

    def generate(self, frequency: float, polynomial: Polynomial,
                duration: float, groove: float = 0.5) -> np.ndarray:
        """Generate bass line with sidechain effect"""
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        chars = polynomial.get_characteristics()

        # Sidechain ducking (simulates kick pumping)
        sidechain = 1 - 0.3 * np.exp(-((t % 0.7) * 10))

        # Main tone
        wave = self.engine.generate_sine_modulo(
            frequency=frequency,
            duration=duration,
            polynomial=polynomial,
            n_harmonics=8,
            base_strength=0.6
        )

        # Lowpass filter for warmth
        cutoff = 400 + chars['warmth'] * 400
        b, a = signal.butter(2, cutoff / (self.sample_rate / 2), 'low')
        wave = signal.filtfilt(b, a, wave)

        return wave * sidechain * groove


class ChordGenerator(DrumGenerator):
    """Polynomial-driven chord pad"""

    def generate(self, root_freq: float, polynomial: Polynomial,
                duration: float, jazziness: float = 0.3) -> np.ndarray:
        """Generate 7th chord with polynomial texture"""
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        # 7th chord intervals
        intervals = [1, 1.2, 1.5, 1.8]  # Root, 3rd, 5th, 7th

        chord = np.zeros(num_samples)
        for interval in intervals:
            freq = root_freq * interval
            # Slight detune for chorus effect
            detune = 1 + np.random.uniform(-0.005, 0.005)

            voice = self.engine.generate_sine_modulo(
                frequency=freq * detune,
                duration=duration,
                polynomial=polynomial,
                n_harmonics=12,
                base_strength=0.7
            )
            chord += voice

        chord = chord / len(intervals)

        # Slow attack
        attack = np.minimum(t * 2, 1)

        return chord * attack * jazziness
