#!/bin/bash
# Quick install script

echo "Installing PolyTrig Synthesizer..."

pip install -e .

echo ""
echo "Installation complete!"
echo "Usage: polytrig \"4x^4 + 3x^5\" -o beat.wav"
