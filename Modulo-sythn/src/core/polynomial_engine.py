"""
polytrig_synth/core/polynomial_engine.py

Core polynomial mathematics and modulo-trigonometry engine.
Cross-platform compatible (Windows, macOS, Linux)
"""

import numpy as np
from typing import List, Tuple, Union, Optional
from dataclasses import dataclass
import math


@dataclass
class PolynomialTerm:
    """Represents a single term: coefficient * x^power"""
    coefficient: float
    power: float

    def __repr__(self):
        if self.power == 0:
            return f"{self.coefficient:.2f}"
        elif self.power == 1:
            return f"{self.coefficient:.2f}x"
        else:
            return f"{self.coefficient:.2f}x^{self.power:.2f}"


class Polynomial:
    """
    Polynomial equation handler for sound synthesis.

    Format: [[coeff, power], [coeff, power], ...]
    Example: [[4, 4], [3, 5], [2, 3]] = 4x⁴ + 3x⁵ + 2x³
    """

    def __init__(self, terms: Union[List[List[float]], str]):
        """
        Initialize polynomial from list or string.

        Args:
            terms: List of [coeff, power] pairs or string like "4x^4 + 3x^5"
        """
        self.terms: List[PolynomialTerm] = []
        self.integral_terms: List[PolynomialTerm] = []
        self.derivative_terms: List[PolynomialTerm] = []

        if isinstance(terms, str):
            self._parse_string(terms)
        else:
            self._parse_list(terms)

        self._compute_calculus()

    def _parse_list(self, terms: List[List[float]]):
        """Parse from list format"""
        for term in terms:
            if len(term) >= 2:
                coeff = float(term[0])
                power = float(term[1])
                self.terms.append(PolynomialTerm(coeff, power))

    def _parse_string(self, expr: str):
        """Parse from string like '4x^4 + 3x^5 + 2x'"""
        expr = expr.replace(' ', '').replace('-', '+-')
        parts = expr.split('+')

        for part in parts:
            if not part:
                continue

            if 'x^' in part:
                coeff_str, power_str = part.split('x^')
                coeff = float(coeff_str) if coeff_str else 1.0
                power = float(power_str)
            elif 'x' in part:
                coeff_str = part.replace('x', '')
                coeff = float(coeff_str) if coeff_str else 1.0
                power = 1.0
            else:
                coeff = float(part)
                power = 0.0

            self.terms.append(PolynomialTerm(coeff, power))

    def _compute_calculus(self):
        """Compute integral and derivative terms"""
        # Integral: ∫cx^n = c/(n+1) * x^(n+1)
        for term in self.terms:
            if term.power != -1:  # Avoid log case
                new_coeff = term.coefficient / (term.power + 1)
                new_power = term.power + 1
                self.integral_terms.append(PolynomialTerm(new_coeff, new_power))

        # Derivative: d/dx(cx^n) = cn * x^(n-1)
        for term in self.terms:
            if term.power != 0:
                new_coeff = term.coefficient * term.power
                new_power = term.power - 1
                self.derivative_terms.append(PolynomialTerm(new_coeff, new_power))

    def evaluate(self, x: float, use_integral: bool = False, 
                 use_derivative: bool = False) -> float:
        """
        Evaluate polynomial at point x.

        Args:
            x: Input value
            use_integral: Use integral form
            use_derivative: Use derivative form
        """
        if use_integral:
            terms = self.integral_terms
        elif use_derivative:
            terms = self.derivative_terms
        else:
            terms = self.terms

        result = 0.0
        for term in terms:
            result += term.coefficient * (x ** term.power)
        return result

    def get_characteristics(self) -> dict:
        """
        Get sonic characteristics from polynomial.
        Returns dict with features for sound synthesis.
        """
        if not self.terms:
            return {}

        coeffs = [t.coefficient for t in self.terms]
        powers = [t.power for t in self.terms]

        return {
            'complexity': len(self.terms),
            'total_coefficient_sum': sum(coeffs),
            'total_power_sum': sum(powers),
            'max_power': max(powers) if powers else 0,
            'min_power': min(powers) if powers else 0,
            'coefficient_variance': np.var(coeffs) if len(coeffs) > 1 else 0,
            'brightness': sum(powers) / len(powers) if powers else 0,  # High powers = bright
            'warmth': 1.0 / (1.0 + sum(powers) / 10),  # Low powers = warm
            'aggression': max(abs(c) for c in coeffs) if coeffs else 0,
        }

    def __repr__(self):
        return " + ".join([str(t) for t in self.terms])

    def to_dict(self) -> List[List[float]]:
        """Export to list format"""
        return [[t.coefficient, t.power] for t in self.terms]


class ModuloTrigEngine:
    """
    Core modulo-trigonometry synthesis engine.
    Generates waveforms using modulo arithmetic instead of transcendental functions.
    """

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.phase_accumulator = 0.0

    def generate_sine_modulo(self, frequency: float, duration: float, 
                            polynomial: Polynomial,
                            n_harmonics: int = 8,
                            base_strength: float = 0.5) -> np.ndarray:
        """
        Generate sine-like wave using modulo arithmetic.

        Uses overlapping sawtooth waves with polynomial-driven variation.
        """
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate

        # Get polynomial characteristics
        chars = polynomial.get_characteristics()

        # Base frequency with polynomial modulation
        base_freq = frequency
        mod_depth = 0.02 * (chars.get('aggression', 1) / 10)

        # Phase accumulation
        phase = np.cumsum(base_freq / self.sample_rate * 
                         (1 + mod_depth * np.sin(2 * np.pi * 0.5 * t)))
        phase = phase % 1.0

        # Base wave (triangle for warmth)
        x = 2 * np.pi * phase
        base_wave = (2 / np.pi) * np.arcsin(np.sin(x))

        # Modulo texture
        period = self.sample_rate / base_freq
        mod_wave = np.zeros(num_samples)

        # Number of layers from complexity
        n_layers = min(16, max(4, n_harmonics + int(chars.get('complexity', 4))))

        for k in range(n_layers):
            # Polynomial-driven phase offset
            phase_offset = (k * period / (2 * n_layers) + 
                          chars.get('total_coefficient_sum', 0) % period)

            mod_period = period / (k + 1)
            shifted = np.arange(num_samples) + phase_offset
            partial = shifted % mod_period
            normalized = (2 * partial / mod_period) - 1

            # Weight from polynomial
            weight = 1.0 / ((k + 1) ** (1.5 - 0.3 * chars.get('warmth', 0.5)))
            mod_wave += normalized * weight

        # Normalize
        total_weight = sum([1.0/((k+1)**(1.5-0.3*chars.get('warmth',0.5))) 
                           for k in range(n_layers)])
        mod_wave = mod_wave / total_weight

        # Mix
        output = base_strength * base_wave + (1 - base_strength) * mod_wave

        return output

    def generate_sawtooth(self, frequency: float, duration: float) -> np.ndarray:
        """Generate pure sawtooth using modulo"""
        num_samples = int(self.sample_rate * duration)
        period = self.sample_rate / frequency
        samples = np.arange(num_samples)
        return 2 * (samples % period) / period - 1

    def generate_square(self, frequency: float, duration: float) -> np.ndarray:
        """Generate square wave using modulo"""
        saw = self.generate_sawtooth(frequency, duration)
        return np.sign(saw)

    def generate_triangle(self, frequency: float, duration: float) -> np.ndarray:
        """Generate triangle wave using modulo"""
        saw = self.generate_sawtooth(frequency, duration)
        return 2 * np.abs(2 * (saw - np.floor(saw + 0.5))) - 1
