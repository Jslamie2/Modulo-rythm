"""
Setup script for PolyTrig Synthesizer
"""

from setuptools import setup, find_packages
from pathlib import Path

this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="polytrig-synth",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Polynomial Modulo-Trig Synthesizer for Lofi Beats and Game Audio",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/polytrig-synth",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Musicians",
        "Topic :: Multimedia :: Sound/Audio :: Sound Synthesis",
        "Topic :: Games/Entertainment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.20.0",
        "scipy>=1.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.9",
        ],
        "gui": [
            "tkinter",
        ],
    },
    entry_points={
        "console_scripts": [
            "polytrig=cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.json", "*.wav", "*.txt"],
    },
)
