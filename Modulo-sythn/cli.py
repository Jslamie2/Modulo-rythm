#!/usr/bin/env python3
"""
polytrig_synth/cli.py

Command-line interface for PolyTrig Synthesizer.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from synthesizer import PolyTrigSynthesizer
from core.polynomial_engine import Polynomial


def main():
    parser = argparse.ArgumentParser(
        description='PolyTrig Synthesizer - Generate lofi beats from polynomial equations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate beat from polynomial
  python cli.py "4x^4 + 3x^5 + 2x^3" -o beat.wav

  # Generate with specific BPM and pattern
  python cli.py "2x^2 + 1x^3" -o chill.wav --bpm 75 --pattern chill

  # Generate game SFX
  python cli.py "8x^8" -o laser.wav --sfx laser

  # Analyze polynomial
  python cli.py "5x^3 + 3x^4" --analyze
        """
    )

    parser.add_argument('polynomial', 
                       help='Polynomial equation (e.g., "4x^4 + 3x^5")')

    parser.add_argument('-o', '--output', 
                       default='output.wav',
                       help='Output filename (default: output.wav)')

    parser.add_argument('--bpm', 
                       type=float, 
                       default=85,
                       help='Tempo in BPM (default: 85)')

    parser.add_argument('--pattern',
                       choices=['boom_bap', 'chill', 'jazzy', 'minimal', 'trap'],
                       default='chill',
                       help='Drum pattern style (default: chill)')

    parser.add_argument('--bars',
                       type=int,
                       default=4,
                       help='Number of bars (default: 4)')

    parser.add_argument('--key',
                       default='A',
                       help='Musical key (default: A)')

    parser.add_argument('--scale',
                       default='minor',
                       help='Scale type (default: minor)')

    parser.add_argument('--sfx',
                       choices=['impact', 'laser', 'powerup', 'explosion'],
                       help='Generate sound effect instead of beat')

    parser.add_argument('--drone',
                       action='store_true',
                       help='Generate evolving drone instead of beat')

    parser.add_argument('--duration',
                       type=float,
                       default=10.0,
                       help='Duration for drone/SFX (default: 10s)')

    parser.add_argument('--analyze',
                       action='store_true',
                       help='Analyze polynomial and show characteristics')

    parser.add_argument('--format',
                       choices=['wav', 'raw', 'unity', 'unreal', 'godot'],
                       default='wav',
                       help='Export format (default: wav)')

    parser.add_argument('--sample-rate',
                       type=int,
                       default=44100,
                       help='Sample rate (default: 44100)')

    args = parser.parse_args()

    # Initialize synthesizer
    print(f"🎹 PolyTrig Synthesizer")
    print(f"   Polynomial: {args.polynomial}")
    print(f"   Sample Rate: {args.sample_rate} Hz")
    print()

    synth = PolyTrigSynthesizer(sample_rate=args.sample_rate)

    # Analyze if requested
    if args.analyze:
        print("📊 Analyzing polynomial...")
        analysis = synth.analyze_polynomial(args.polynomial)

        print("
Characteristics:")
        print(f"  Complexity: {analysis['complexity']} terms")
        print(f"  Brightness: {analysis['brightness']:.2f}")
        print(f"  Warmth: {analysis['warmth']:.2f}")
        print(f"  Aggression: {analysis['aggression']:.2f}")
        print(f"
Recommendations:")
        print(f"  BPM: {analysis['recommended_bpm']}")
        print(f"  Pattern: {analysis['recommended_pattern']}")
        return

    # Generate audio
    print("🎵 Generizing audio...")

    if args.sfx:
        print(f"   Type: {args.sfx} SFX")
        audio = synth.generate_sfx(
            args.polynomial,
            sound_type=args.sfx,
            duration=args.duration
        )

    elif args.drone:
        print(f"   Type: Drone ({args.duration}s)")
        audio = synth.generate_drone(
            args.polynomial,
            duration=args.duration
        )

    else:
        print(f"   Pattern: {args.pattern}")
        print(f"   BPM: {args.bpm}")
        print(f"   Bars: {args.bars}")
        print(f"   Key: {args.key} {args.scale}")

        audio = synth.generate_beat(
            args.polynomial,
            bpm=args.bpm,
            pattern=args.pattern,
            length_bars=args.bars,
            key=args.key,
            scale=args.scale
        )

    # Export
    print(f"
💾 Exporting to {args.output}...")
    output_path = synth.export(audio, args.output, format=args.format)

    # Show info
    info = synth.exporter.get_info(audio)
    print(f"
✅ Done!")
    print(f"   File: {output_path}")
    print(f"   Duration: {info['duration']:.2f}s")
    print(f"   Peak: {info['peak_amplitude']:.2f}")
    print(f"   RMS: {info['rms_amplitude']:.2f}")


if __name__ == '__main__':
    main()
