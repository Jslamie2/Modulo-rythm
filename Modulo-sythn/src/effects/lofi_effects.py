"""
polytrig_synth/effects/lofi_effects.py

Essential lofi effects chain for authentic vintage sound.
PURE NUMPY VERSION - NO SCIPY REQUIRED
"""

import numpy as np
from typing import Optional


class LofiEffectChain:
    """Complete lofi effects processing chain"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.vinyl_crackle_intensity = 0.03
        self.tape_hiss_intensity = 0.015
        self.bit_depth = 4
        self.lowpass_freq = 3500
        self.saturation_amount = 1.5

    def process(self, audio: np.ndarray, 
               vinyl_crackle: Optional[float] = None,
               tape_hiss: Optional[float] = None,
               bit_crush: Optional[int] = None,
               lowpass: Optional[float] = None,
               saturation: Optional[float] = None) -> np.ndarray:
        """
        Apply full lofi effect chain.
        """
        # Use defaults if not specified
        vc = vinyl_crackle if vinyl_crackle is not None else self.vinyl_crackle_intensity
        th = tape_hiss if tape_hiss is not None else self.tape_hiss_intensity
        bc = bit_crush if bit_crush is not None else self.bit_depth
        lp = lowpass if lowpass is not None else self.lowpass_freq
        sat = saturation if saturation is not None else self.saturation_amount

        result = audio.copy()

        # 1. Bit Crushing (reduce bit depth)
        if bc < 16:
            result = self._bit_crush(result, bc)

        # 2. Add Vinyl Crackle
        if vc > 0:
            result = self._add_vinyl_crackle(result, vc)

        # 3. Add Tape Hiss
        if th > 0:
            result = self._add_tape_hiss(result, th)

        # 4. Lowpass Filter (warm, dark tone)
        if lp < self.sample_rate / 2:
            result = self._lowpass_filter(result, lp)

        # 5. Saturation (soft clipping)
        if sat > 0:
            result = self._saturate(result, sat)

        # 6. Stereo widening (if stereo)
        if len(result.shape) > 1 and result.shape[1] == 2:
            result = self._stereo_widen(result)

        return result

    def _bit_crush(self, audio: np.ndarray, bits: int) -> np.ndarray:
        """Reduce bit depth for digital crunch"""
        max_val = np.max(np.abs(audio))
        if max_val == 0:
            return audio

        # Quantize to specified bit depth
        levels = 2 ** (bits - 1)
        audio_normalized = audio / max_val
        audio_quantized = np.round(audio_normalized * levels) / levels
        return audio_quantized * max_val

    def _add_vinyl_crackle(self, audio: np.ndarray, intensity: float) -> np.ndarray:
        """Add vinyl record crackle and pops"""
        num_samples = len(audio)

        # Random pops
        crackle = np.random.choice([-1, 0, 1], size=num_samples, p=[0.001, 0.998, 0.001])

        # Simple lowpass filter using moving average (replaces signal.butter)
        window_size = 10
        kernel = np.ones(window_size) / window_size
        crackle = np.convolve(crackle, kernel, mode='same')

        return audio + intensity * crackle

    def _add_tape_hiss(self, audio: np.ndarray, intensity: float) -> np.ndarray:
        """Add analog tape hiss (pink noise approximation)"""
        num_samples = len(audio)

        # Generate white noise
        white = np.random.randn(num_samples)

        # Simple pink noise: cumulative sum + normalization
        pink = np.cumsum(white)
        pink = pink / (np.arange(num_samples) + 1)  # 1/f approximation
        pink = pink / np.max(np.abs(pink)) if np.max(np.abs(pink)) > 0 else pink

        return audio + intensity * pink

    def _lowpass_filter(self, audio: np.ndarray, cutoff: float) -> np.ndarray:
        """Apply lowpass filter for warmth using simple RC filter"""
        # RC filter formula: y[n] = y[n-1] + alpha * (x[n] - y[n-1])
        # where alpha = dt / (RC + dt) = cutoff / (cutoff + sample_rate)
        alpha = cutoff / (cutoff + self.sample_rate)
        
        output = np.zeros_like(audio)
        output[0] = audio[0]
        
        for i in range(1, len(audio)):
            output[i] = output[i-1] + alpha * (audio[i] - output[i-1])
        
        return output

    def _saturate(self, audio: np.ndarray, amount: float) -> np.ndarray:
        """Apply tape saturation (soft clipping)"""
        # Tanh saturation
        return np.tanh(audio * amount) / amount

    def _stereo_widen(self, stereo_audio: np.ndarray, width: float = 0.5) -> np.ndarray:
        """Widen stereo field"""
        left = stereo_audio[:, 0]
        right = stereo_audio[:, 1]

        mid = (left + right) / 2
        side = (left - right) / 2

        # Enhance side
        side = side * (1 + width)

        new_left = mid + side
        new_right = mid - side

        return np.column_stack((new_left, new_right))

    def set_preset(self, preset_name: str):
        """Load effect preset"""
        presets = {
            'subtle': {
                'vinyl_crackle': 0.01,
                'tape_hiss': 0.005,
                'bit_crush': 8,
                'lowpass': 5000,
                'saturation': 1.2
            },
            'classic': {
                'vinyl_crackle': 0.03,
                'tape_hiss': 0.015,
                'bit_crush': 4,
                'lowpass': 3500,
                'saturation': 1.5
            },
            'extreme': {
                'vinyl_crackle': 0.06,
                'tape_hiss': 0.03,
                'bit_crush': 2,
                'lowpass': 2000,
                'saturation': 2.0
            },
            'cassette': {
                'vinyl_crackle': 0.02,
                'tape_hiss': 0.04,
                'bit_crush': 5,
                'lowpass': 3000,
                'saturation': 1.8
            }
        }

        if preset_name in presets:
            p = presets[preset_name]
            self.vinyl_crackle_intensity = p['vinyl_crackle']
            self.tape_hiss_intensity = p['tape_hiss']
            self.bit_depth = p['bit_crush']
            self.lowpass_freq = p['lowpass']
            self.saturation_amount = p['saturation']


class WobbleEffect:
    """Tape wow and flutter effect"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate

    def apply(self, audio: np.ndarray, 
             wow_freq: float = 0.5, 
             wow_depth: float = 0.02,
             flutter_freq: float = 4.0,
             flutter_depth: float = 0.005) -> np.ndarray:
        """
        Apply tape speed wobble.
        """
        num_samples = len(audio)
        t = np.arange(num_samples) / self.sample_rate

        # Create wobble modulation
        wow = np.sin(2 * np.pi * wow_freq * t) * wow_depth
        flutter = np.sin(2 * np.pi * flutter_freq * t) * flutter_depth

        # Combined modulation
        modulation = 1 + wow + flutter

        # Apply as pitch variation (simplified)
        indices = np.arange(num_samples) * modulation
        indices = np.clip(indices, 0, num_samples - 1).astype(int)

        return audio[indices]


class ReverbEffect:
    """Simple plate reverb for space"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate

    def apply(self, audio: np.ndarray, 
             decay: float = 0.5, 
             room_size: float = 0.5) -> np.ndarray:
        """Apply simple reverb"""
        # Simple comb filter reverb
        delay_samples = int(room_size * self.sample_rate * 0.05)

        reverb = np.zeros_like(audio)
        reverb[delay_samples:] = audio[:-delay_samples] * decay

        return audio + reverb * 0.3