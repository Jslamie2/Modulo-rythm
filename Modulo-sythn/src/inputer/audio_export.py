"""
polytrig_synth/io/audio_export.py

Cross-platform audio export functionality.
Supports WAV, MP3 (via external encoder), and raw PCM.
"""

import numpy as np
import wave
import struct
from pathlib import Path
from typing import Optional, Union
import platform


class AudioExporter:
    """Export audio to various formats"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.system = platform.system()

    def export_wav(self, audio: np.ndarray, 
                   filename: Union[str, Path],
                   bit_depth: int = 16,
                   normalize: bool = True) -> Path:
        """
        Export audio to WAV file.

        Args:
            audio: Audio data (-1.0 to 1.0)
            filename: Output file path
            bit_depth: 16 or 24
            normalize: Auto-normalize to prevent clipping
        """
        filename = Path(filename)
        filename.parent.mkdir(parents=True, exist_ok=True)

        # Normalize
        if normalize:
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                audio = audio / max_val * 0.95

        # Convert to integers
        if bit_depth == 16:
            audio_int = (audio * 32767).astype(np.int16)
            sampwidth = 2
        elif bit_depth == 24:
            # 24-bit requires special handling
            audio_int = (audio * 8388607).astype(np.int32)
            sampwidth = 3
        else:
            raise ValueError("bit_depth must be 16 or 24")

        # Handle stereo
        if len(audio_int.shape) == 1:
            n_channels = 1
        else:
            n_channels = audio_int.shape[1]

        # Write WAV
        with wave.open(str(filename), 'w') as wav_file:
            wav_file.setnchannels(n_channels)
            wav_file.setsampwidth(sampwidth)
            wav_file.setframerate(self.sample_rate)

            if bit_depth == 16:
                wav_file.writeframes(audio_int.tobytes())
            else:
                # Manual 24-bit packing
                for sample in audio_int:
                    if n_channels == 1:
                        packed = struct.pack('<i', sample)[:3]
                        wav_file.writeframes(packed)
                    else:
                        for ch in sample:
                            packed = struct.pack('<i', ch)[:3]
                            wav_file.writeframes(packed)

        return filename

    def export_raw_pcm(self, audio: np.ndarray, 
                      filename: Union[str, Path],
                      dtype: str = 'float32') -> Path:
        """
        Export raw PCM data for game engines.

        Args:
            audio: Audio data
            filename: Output file path
            dtype: 'float32', 'int16', or 'int32'
        """
        filename = Path(filename)
        filename.parent.mkdir(parents=True, exist_ok=True)

        if dtype == 'float32':
            audio_export = audio.astype(np.float32)
        elif dtype == 'int16':
            audio_export = (audio * 32767).astype(np.int16)
        elif dtype == 'int32':
            audio_export = (audio * 2147483647).astype(np.int32)
        else:
            raise ValueError("dtype must be float32, int16, or int32")

        audio_export.tofile(filename)
        return filename

    def export_for_unity(self, audio: np.ndarray, 
                        filename: Union[str, Path]) -> Path:
        """
        Export audio optimized for Unity game engine.
        Unity prefers 16-bit WAV or raw float data.
        """
        filename = Path(filename)

        # Export as WAV for Unity
        if filename.suffix == '.wav':
            return self.export_wav(audio, filename, bit_depth=16)
        else:
            # Raw float data for AudioClip.SetData
            return self.export_raw_pcm(audio, filename.with_suffix('.pcm'), 
                                      dtype='float32')

    def export_for_unreal(self, audio: np.ndarray,
                         filename: Union[str, Path]) -> Path:
        """
        Export audio optimized for Unreal Engine.
        Unreal prefers 16-bit WAV at 44100 or 48000 Hz.
        """
        return self.export_wav(audio, filename, bit_depth=16)

    def export_for_godot(self, audio: np.ndarray,
                        filename: Union[str, Path]) -> Path:
        """
        Export audio optimized for Godot engine.
        Godot supports WAV and OGG.
        """
        return self.export_wav(audio, filename, bit_depth=16)

    def get_info(self, audio: np.ndarray) -> dict:
        """Get audio file info"""
        return {
            'duration': len(audio) / self.sample_rate,
            'samples': len(audio),
            'sample_rate': self.sample_rate,
            'channels': 1 if len(audio.shape) == 1 else audio.shape[1],
            'peak_amplitude': float(np.max(np.abs(audio))),
            'rms_amplitude': float(np.sqrt(np.mean(audio**2)))
        }


class AudioImporter:
    """Import audio from various formats"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate

    def import_wav(self, filename: Union[str, Path]) -> np.ndarray:
        """Import WAV file"""
        filename = Path(filename)

        with wave.open(str(filename), 'r') as wav_file:
            n_channels = wav_file.getnchannels()
            sampwidth = wav_file.getsampwidth()
            n_frames = wav_file.getnframes()

            raw_data = wav_file.readframes(n_frames)

            if sampwidth == 2:
                dtype = np.int16
                max_val = 32767.0
            elif sampwidth == 3:
                # 24-bit
                dtype = np.int32
                max_val = 8388607.0
            elif sampwidth == 4:
                dtype = np.int32
                max_val = 2147483647.0
            else:
                raise ValueError(f"Unsupported sample width: {sampwidth}")

            audio = np.frombuffer(raw_data, dtype=dtype)

            # Reshape for stereo
            if n_channels == 2:
                audio = audio.reshape(-1, 2)

            # Normalize to -1 to 1
            audio = audio.astype(np.float32) / max_val

            return audio

    def import_raw_pcm(self, filename: Union[str, Path],
                      dtype: str = 'float32',
                      channels: int = 1) -> np.ndarray:
        """Import raw PCM data"""
        filename = Path(filename)

        if dtype == 'float32':
            audio = np.fromfile(filename, dtype=np.float32)
        elif dtype == 'int16':
            audio = np.fromfile(filename, dtype=np.int16).astype(np.float32) / 32767.0
        elif dtype == 'int32':
            audio = np.fromfile(filename, dtype=np.int32).astype(np.float32) / 2147483647.0
        else:
            raise ValueError("dtype must be float32, int16, or int32")

        if channels > 1:
            audio = audio.reshape(-1, channels)

        return audio
