# 🎹Modulo-rythm SYnthesizer

A **polynomial-based modulo-trigonometry synthesizer** for generating lofi beats, game audio, and experimental sounds. Instead of traditional oscillators, this synthesizer uses **modulo arithmetic** and **polynomial equations** to create unique, textured sounds.

## ✨ Features

- 🧮 **Polynomial-Driven**: Input math equations, get unique sounds
- 🎵 **Lofi Beat Generation**: Automatic chill/jazzy beat creation
- 🎮 **Game Audio**: SFX for impacts, lasers, powerups, explosions
- 🌊 **Evolving Drones**: Ambient textures that change over time
- 🔧 **Cross-Platform**: Windows, macOS, Linux support
- 📦 **Game Engine Ready**: Export for Unity, Unreal, Godot

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/polytrig-synth.git
cd polytrig-synth

# Install
pip install -e .
```

### Generate Your First Beat

```bash
# Simple beat
polytrig "4x^4 + 3x^5 + 2x^3" -o my_beat.wav

# With specific BPM and pattern
polytrig "2x^2 + 1x^3" -o chill.wav --bpm 75 --pattern chill

# Analyze polynomial characteristics
polytrig "5x^3 + 3x^4" --analyze
```

### Python API

```python
from polytrig_synth import PolyTrigSynthesizer

# Initialize
synth = PolyTrigSynthesizer()

# Generate beat from polynomial
audio = synth.quick_beat("4x^4 + 3x^5 + 2x^3", bpm=85, pattern='chill')

# Export
synth.export(audio, "output.wav")

# Analyze the polynomial
analysis = synth.analyze_polynomial("4x^4 + 3x^5 + 2x^3")
print(f"Recommended BPM: {analysis['recommended_bpm']}")
```

## 🎨 How It Works

### The Math Behind the Music

Traditional synthesizers use sine waves:
```
y = sin(2πft)
```

PolyTrig uses **modulo arithmetic** to create waves:
```
y = (x mod T) - T/2  ← Sawtooth from modulo
```

By combining multiple modulo operations with different periods (based on your polynomial), we create **interference patterns** that sound like rich, textured waveforms.

### Polynomial → Sound Mapping

| Polynomial Feature | Sound Characteristic |
|-------------------|---------------------|
| High powers (x⁸) | Bright, harsh, digital |
| Low powers (x²) | Warm, bassy, analog |
| High coefficients | Aggressive, loud |
| Low coefficients | Soft, gentle |
| Many terms | Complex, textured |
| Few terms | Simple, pure |

## 🎹 Usage Examples

### Generate Different Vibes

```bash
# Warm and mellow (low powers)
polytrig "2x^2 + 1x^3" -o warm.wav --bpm 70

# Harsh and digital (high powers)
polytrig "8x^8 + 4x^9" -o harsh.wav --bpm 100

# Complex texture (many terms)
polytrig "5x^3 + 3x^4 + 2x^5 + 1x^2" -o complex.wav
```

### Game Audio

```bash
# Laser sound
polytrig "8x^8" -o laser.wav --sfx laser

# Impact/Explosion
polytrig "4x^4 + 2x^2" -o impact.wav --sfx impact

# Powerup
polytrig "2x^2 + 1x^3" -o powerup.wav --sfx powerup
```

### Ambient Drones

```bash
# 30-second evolving drone
polytrig "3x^3 + 2x^5" -o drone.wav --drone --duration 30
```

## 🔧 Command-Line Options

```
usage: polytrig [-h] [-o OUTPUT] [--bpm BPM] [--pattern PATTERN]
                [--bars BARS] [--key KEY] [--scale SCALE]
                [--sfx {impact,laser,powerup,explosion}] [--drone]
                [--duration DURATION] [--analyze] [--format FORMAT]
                [--sample-rate SAMPLE_RATE]
                polynomial

positional arguments:
  polynomial            Polynomial equation (e.g., "4x^4 + 3x^5")

optional arguments:
  -h, --help            show this help message and exit
  -o, --output          Output filename (default: output.wav)
  --bpm                 Tempo in BPM (default: 85)
  --pattern             Drum pattern: boom_bap, chill, jazzy, minimal, trap
  --bars                Number of bars (default: 4)
  --key                 Musical key (default: A)
  --scale               Scale type (default: minor)
  --sfx                 Generate sound effect instead of beat
  --drone               Generate evolving drone
  --duration            Duration for drone/SFX (default: 10s)
  --analyze             Analyze polynomial characteristics
  --format              Export format: wav, raw, unity, unreal, godot
  --sample-rate         Sample rate (default: 44100)
```

## 🎮 Game Engine Integration

### Unity
```python
# Generate and export for Unity
audio = synth.generate_sfx("8x^8", sound_type='laser')
synth.export(audio, "laser.wav", format='unity')
# Or raw PCM for AudioClip.SetData()
synth.export(audio, "laser.pcm", format='raw')
```

### Unreal Engine
```python
audio = synth.generate_sfx("4x^4", sound_type='impact')
synth.export(audio, "impact.wav", format='unreal')
```

### Godot
```python
audio = synth.quick_beat("2x^2 + 1x^3", bpm=80)
synth.export(audio, "background.wav", format='godot')
```

## 🏗️ Building from Source

### Windows
```batch
build_scripts\build_windows.bat
```

### macOS
```bash
chmod +x build_scripts/build_unix.sh
./build_scripts/build_unix.sh
```

### Linux
```bash
chmod +x build_scripts/build_unix.sh
./build_scripts/build_unix.sh
```

## 🧪 Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests/
```

## 📁 Project Structure

```
polytrig_synth/
├── src/
│   ├── core/               # Polynomial engine
│   │   └── polynomial_engine.py
│   ├── generators/         # Sound generators
│   │   ├── drum_generators.py
│   │   └── sequencer.py
│   ├── effects/            # Lofi effects
│   │   └── lofi_effects.py
│   ├── io/                 # Audio I/O
│   │   └── audio_export.py
│   └── synthesizer.py      # Main interface
├── tests/                  # Unit tests
├── examples/               # Example scripts
├── resources/              # Presets and wavetables
├── build_scripts/          # Build scripts
└── cli.py                  # Command-line interface
```

## 🎓 Theory

### Why Modulo-Trig?

Traditional synthesis uses **Fourier series** (summing sine waves):
```
square_wave = sin(x) + sin(3x)/3 + sin(5x)/5 + ...
```

Our approach uses **modulo interference**:
```
wave = (x mod T₁) + (x mod T₂) + (x mod T₃) + ...
```

**Advantages:**
- Integer arithmetic only (fast, no FPU needed)
- Natural "grit" and "texture"
- Unique character from polynomial coefficients
- Works on microcontrollers and retro hardware

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- GUI interface (Tkinter/PyQt)
- More drum patterns
- Additional effects (reverb, delay)
- Real-time synthesis
- MIDI input support

## 📄 License

MIT License - see LICENSE file

## 🙏 Acknowledgments
- Got curious from my computer science(cs220 project)
- Inspired by bitwise synthesis techniques
- Lofi aesthetic from vintage samplers
- Polynomial mathematics from number theory

---

**Made with 🎵 and 🧮**
