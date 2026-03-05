# Audio Visualizer

A real-time audio visualization tool with both text and graphics modes.

## Features

- **OS Detection**: Automatically detects Windows, macOS, or Linux
- **Real-time Audio Analysis**: Captures system audio and analyzes it in real-time
- **Bass Measurement**: Specifically measures and visualizes bass frequencies
- **Multiple Visualization Styles**:
  - **Text Mode**: Terminal-based bar visualization
  - **Graphics Mode**: Fancy matplotlib visualizations

## Installation

### Prerequisites
- Python 3.7+
- sounddevice
- numpy
- matplotlib (for graphics mode)

### Quick Start

**Windows:**
```bash
run_audio_visualizer.bat
```

**Linux/macOS:**
```bash
chmod +x run_audio_visualizer.sh
./run_audio_visualizer.sh
```

**Manual Installation:**
```bash
pip install -r requirements.txt
```

## Usage

### Text Visualizer (Default)
```bash
python audio_visualizer.py
```

Shows a real-time terminal display with:
- Overall RMS level bar
- Bass/Mid/Treble frequency separation
- 10-band frequency spectrum

### Graphics Visualizer

**Full Dashboard:**
```bash
python graphics_demo.py --style graphics
```

Displays:
- Overall RMS level meter
- 10-band frequency spectrum
- Bass/Mid/Treble breakdown bars
- Real-time metrics display

**Minimal Spectrum:**
```bash
python graphics_demo.py --style minimal
```

Shows just the 10-band frequency spectrum.

**Waveform View:**
```bash
python graphics_demo.py --style waveform
```

Displays waveform + frequency spectrum.

## Project Structure

```
gviz/
├── audio_visualizer.py      # Main text-based visualizer
├── graphics_demo.py         # Graphics visualizer entry point
├── audio_analyzer.py        # Audio analysis engine (FFT, frequency bands)
├── visualizers.py           # Abstract visualization layer
├── graphics_visualizer.py   # Matplotlib-based visualizers
├── requirements.txt         # Python dependencies
├── run_audio_visualizer.bat # Windows setup script
└── run_audio_visualizer.sh  # Linux/macOS setup script
```

## Architecture

The project uses an abstracted visualization layer:

1. **AudioAnalyzer**: Processes raw audio, extracts metrics (RMS, frequency bands, energy levels)
2. **BaseVisualizer**: Abstract interface for all visualizers
3. **Concrete Visualizers**:
   - `TextBarVisualizer` - Terminal output
   - `SimpleSpectrumVisualizer` - Text spectrum only
   - `FullMetricsVisualizer` - Detailed text metrics
   - `GraphicsVisualizer` - Full matplotlib dashboard
   - `MinimalGraphicsVisualizer` - Minimal matplotlib view
   - `WaveformVisualizer` - Waveform + spectrum
4. **VisualizerFactory**: Creates visualizers by style name

### Adding Custom Visualizers

```python
from visualizers import BaseVisualizer, VisualizerFactory

class MyVisualizer(BaseVisualizer):
    def render(self, metrics):
        # Your visualization code here
        pass

# Register with factory
VisualizerFactory.register('my_style', MyVisualizer)

# Use it
visualizer = VisualizerFactory.create('my_style')
```

## Audio Devices

### Windows
- **Stereo Mix**: Captures system audio (recommended)
- **Microphone**: Captures microphone input
- Falls back to default input device if Stereo Mix unavailable

### macOS
- Uses default input device via CoreAudio

### Linux
- Uses default input device via ALSA

## Frequency Ranges

- **Bass**: 20-250 Hz
- **Mid**: 250-2000 Hz
- **Treble**: 2000+ Hz

## Troubleshooting

**"Stereo Mix not found"**: Enable Stereo Mix in Windows audio settings (Control Panel → Sound → Recording)

**No audio captured**: Check default input device is correctly selected

**Graphics window not appearing**: Ensure matplotlib backend is properly configured

## Performance

- Text mode: ~1-2% CPU usage
- Graphics mode: ~5-10% CPU usage (depends on system)

## License

MIT
