#!/usr/bin/env python3
"""
examples/basic_usage.py

Basic usage examples for PolyTrig Synthesizer.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from synthesizer import PolyTrigSynthesizer


def example_1_simple_beat():
    """Generate a simple lofi beat"""
    print("Example 1: Simple Beat")

    synth = PolyTrigSynthesizer()

    # Generate beat from polynomial
    audio = synth.quick_beat("4x^4 + 3x^5 + 2x^3", bpm=85)

    # Export
    synth.export(audio, "example1_beat.wav")
    print("Saved: example1_beat.wav\n")


def example_2_different_vibes():
    """Generate different vibes with different polynomials"""
    print("Example 2: Different Vibes")

    synth = PolyTrigSynthesizer()

    vibes = [
        ("Warm", "2x^2 + 1x^3", 70, "chill"),
        ("Harsh", "8x^8 + 4x^9", 100, "trap"),
        ("Complex", "5x^3 + 3x^4 + 2x^5", 85, "jazzy"),
    ]

    for name, poly, bpm, pattern in vibes:
        audio = synth.generate_beat(poly, bpm=bpm, pattern=pattern, length_bars=2)
        filename = f"example2_{name.lower()}.wav"
        synth.export(audio, filename)
        print(f"  {name}: {filename}")

    print()


def example_3_analyze_polynomial():
    """Analyze polynomial characteristics"""
    print("Example 3: Polynomial Analysis")

    synth = PolyTrigSynthesizer()

    polynomials = [
        "2x^2 + 1x^3",
        "8x^8",
        "4x^4 + 3x^5 + 2x^3 + 1x^2"
    ]

    for poly_str in polynomials:
        analysis = synth.analyze_polynomial(poly_str)
        print(f"\nPolynomial: {poly_str}")
        print(f"  Complexity: {analysis['complexity']}")
        print(f"  Brightness: {analysis['brightness']:.2f}")
        print(f"  Warmth: {analysis['warmth']:.2f}")
        print(f"  Recommended: {analysis['recommended_bpm']} BPM, {analysis['recommended_pattern']}")


def example_4_game_sfx():
    """Generate game sound effects"""
    print("\nExample 4: Game SFX")

    synth = PolyTrigSynthesizer()

    sfx_types = ['impact', 'laser', 'powerup', 'explosion']

    for sfx in sfx_types:
        audio = synth.generate_sfx("4x^4 + 2x^2", sound_type=sfx, duration=1.0)
        filename = f"example4_{sfx}.wav"
        synth.export(audio, filename)
        print(f"  {sfx}: {filename}")

    print()


def example_5_drone():
    """Generate ambient drone"""
    print("Example 5: Ambient Drone")

    synth = PolyTrigSynthesizer()

    audio = synth.generate_drone("3x^3 + 2x^5", frequency=110, duration=10.0)
    synth.export(audio, "example5_drone.wav")
    print("Saved: example5_drone.wav\n")


def example_6_game_engine_export():
    """Export for game engines"""
    print("Example 6: Game Engine Export")

    synth = PolyTrigSynthesizer()
    audio = synth.generate_sfx("8x^8", sound_type='laser')

    # Export for different engines
    synth.export(audio, "example6_unity.wav", format='unity')
    synth.export(audio, "example6_unreal.wav", format='unreal')
    synth.export(audio, "example6_godot.wav", format='godot')

    print("  Unity: example6_unity.wav")
    print("  Unreal: example6_unreal.wav")
    print("  Godot: example6_godot.wav\n")


if __name__ == '__main__':
    print("="*60)
    print("PolyTrig Synthesizer - Examples")
    print("="*60)
    print()

    example_1_simple_beat()
    example_2_different_vibes()
    example_3_analyze_polynomial()
    example_4_game_sfx()
    example_5_drone()
    example_6_game_engine_export()

    print("="*60)
    print("All examples complete!")
    print("="*60)
