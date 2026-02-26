#!/usr/bin/env python3
"""
examples/advanced_usage.py

Advanced usage: Custom patterns, effects, and real-time parameters.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import numpy as np
from synthesizer import PolyTrigSynthesizer
from core.polynomial_engine import Polynomial
from effects.lofi_effects import LofiEffectChain


def example_custom_pattern():
    """Create custom drum pattern"""
    print("Advanced Example 1: Custom Pattern")

    synth = PolyTrigSynthesizer()

    # Access sequencer directly for custom patterns
    seq = synth.sequencer

    # Define custom 16-step pattern
    custom_pattern = {
        'kick':  [1,0,0,1, 0,0,1,0, 1,0,0,0, 0,1,0,0],
        'snare': [0,0,0,0, 1,0,0,0, 0,0,0,0, 1,0,1,0],
        'hat':   [1,1,1,1, 1,1,1,1, 1,1,1,1, 1,1,1,1],
    }

    # Override default patterns
    seq.patterns['custom'] = custom_pattern

    # Generate with custom pattern
    poly = Polynomial("4x^4 + 3x^5")
    audio = synth.generate_beat(poly, pattern='custom', bpm=90)
    synth.export(audio, "advanced_custom_pattern.wav")
    print("Saved: advanced_custom_pattern.wav\n")


def example_effect_chain():
    """Custom effects processing"""
    print("Advanced Example 2: Custom Effects")

    synth = PolyTrigSynthesizer()

    # Generate base audio
    audio = synth.quick_beat("2x^2 + 1x^3", bpm=80)

    # Apply custom effects
    effects = LofiEffectChain()

    # Try different effect presets
    presets = ['subtle', 'classic', 'extreme', 'cassette']

    for preset in presets:
        effects.set_preset(preset)
        processed = effects.process(audio)
        synth.export(processed, f"advanced_effects_{preset}.wav")
        print(f"  {preset}: advanced_effects_{preset}.wav")

    print()


def example_morphing():
    """Morph between two polynomials"""
    print("Advanced Example 3: Polynomial Morphing")

    synth = PolyTrigSynthesizer()

    poly1 = Polynomial("2x^2 + 1x^3")  # Warm
    poly2 = Polynomial("8x^8")          # Harsh

    # Generate 4 bars, morphing from poly1 to poly2
    bar_duration = 4 * (60/85)  # 4 beats at 85 BPM
    samples_per_bar = int(synth.sample_rate * bar_duration)

    full_audio = []

    for i in range(4):
        # Interpolate polynomial coefficients
        t = i / 3  # 0 to 1

        # Simple morph: weighted average
        morph_poly = Polynomial([
            [poly1.terms[0].coefficient * (1-t) + poly2.terms[0].coefficient * t, 
             poly1.terms[0].power * (1-t) + poly2.terms[0].power * t]
        ])

        audio = synth.generate_beat(morph_poly, bpm=85, length_bars=1)
        full_audio.append(audio[:samples_per_bar])

    final_audio = np.concatenate(full_audio)
    synth.export(final_audio, "advanced_morphing.wav")
    print("Saved: advanced_morphing.wav\n")


def example_stochastic():
    """Stochastic/generative beat"""
    print("Advanced Example 4: Generative Beat")

    import random

    synth = PolyTrigSynthesizer()

    # Random polynomial
    terms = random.randint(2, 5)
    poly_list = []
    for _ in range(terms):
        coeff = random.choice([1, 2, 3, 4, 5])
        power = random.choice([2, 3, 4, 5, 6, 7, 8])
        poly_list.append([coeff, power])

    random_poly = Polynomial(poly_list)
    print(f"Random polynomial: {random_poly}")

    # Random parameters
    bpm = random.randint(70, 100)
    pattern = random.choice(['chill', 'jazzy', 'minimal'])

    audio = synth.generate_beat(random_poly, bpm=bpm, pattern=pattern)
    synth.export(audio, "advanced_generative.wav")
    print(f"Generated at {bpm} BPM with {pattern} pattern")
    print("Saved: advanced_generative.wav\n")


if __name__ == '__main__':
    print("="*60)
    print("PolyTrig Synthesizer - Advanced Examples")
    print("="*60)
    print()

    example_custom_pattern()
    example_effect_chain()
    example_morphing()
    example_stochastic()

    print("="*60)
    print("Advanced examples complete!")
    print("="*60)
