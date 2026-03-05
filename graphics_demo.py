#!/usr/bin/env python3
"""
Graphics Visualizer Demo
Run the audio visualizer with matplotlib graphics
"""

import platform
import sys
import numpy as np
import time
import threading

# Configure matplotlib backend BEFORE importing visualizers
import matplotlib
matplotlib.use('TkAgg')  # Use TkAgg backend for better cross-platform compatibility
import matplotlib.pyplot as plt

from audio_analyzer import AudioAnalyzer
from visualizers import VisualizerFactory


def get_operating_system():
    """Determine the operating system"""
    system = platform.system()
    release = platform.release()
    return f"{system} {release}"


def get_audio_backend():
    """Determine the appropriate audio backend based on OS"""
    system = platform.system()
    
    if system == "Windows":
        return "wasapi"
    elif system == "Darwin":
        return "coreaudio"
    elif system == "Linux":
        return "alsa"
    else:
        return "unknown"


def initialize_audio_stream():
    """Initialize audio stream using sounddevice"""
    try:
        import sounddevice as sd
        
        # Try to find Stereo Mix or system audio first
        devices = sd.query_devices()
        device_index = None
        
        # Look for Stereo Mix (system audio)
        for i, device in enumerate(devices):
            if isinstance(device, dict):
                if 'Stereo Mix' in device.get('name', ''):
                    device_index = i
                    break
        
        # If no Stereo Mix, use default input device
        if device_index is None:
            device_info = sd.query_devices(kind='input')
            if isinstance(device_info, dict):
                device_index = sd.default.device[0]
            else:
                device_index = device_info['index']
        
        # Get device info and sample rate
        device_info = sd.query_devices(device_index)
        samplerate = int(device_info['default_samplerate'])
        
        print(f"  Using device: {device_info['name']}")
        
        return sd, samplerate, device_index
    except ImportError:
        print("Error: sounddevice not installed. Install with: pip install sounddevice numpy")
        sys.exit(1)
    except Exception as e:
        print(f"Error initializing audio: {e}")
        sys.exit(1)


def get_audio_chunk(sd, samplerate, device_index, duration=0.05, channels=1):
    """
    Read a chunk of audio from the system's input device
    
    Args:
        sd: sounddevice module
        samplerate: Sample rate in Hz
        device_index: Index of the audio device to use
        duration: Duration of chunk in seconds
        channels: Number of audio channels
    
    Returns:
        numpy array of audio samples
    """
    try:
        # Try with int16 first for better compatibility
        chunk = sd.rec(int(samplerate * duration), samplerate=samplerate, 
                       channels=channels, dtype=np.int16, blocking=True, device=device_index)
        # Convert to float32 and normalize to -1.0 to 1.0 range
        chunk = chunk.astype(np.float32) / 32768.0
        return chunk.flatten()
    except Exception as e:
        print(f"Error reading audio: {e}")
        return None


def run_graphics_visualizer(style='graphics'):
    """
    Run the audio visualizer with graphics
    
    Args:
        style: str, visualizer style ('graphics', 'minimal', or 'waveform')
    """
    print("=" * 50)
    print("Audio Visualizer - Graphics Mode")
    print("=" * 50)
    
    # Detect OS
    os_info = get_operating_system()
    print(f"\nOperating System: {os_info}")
    
    # Determine audio backend
    backend = get_audio_backend()
    print(f"Audio Backend: {backend}")
    
    # Initialize audio stream
    print("\nInitializing audio stream...")
    sd, samplerate, device_index = initialize_audio_stream()
    print(f"Sample Rate: {samplerate} Hz")
    print(f"Visualizer style: {style}")
    print(f"Close the window to stop\n")
    
    # Create analyzer and visualizer
    analyzer = AudioAnalyzer(samplerate)
    visualizer = VisualizerFactory.create(style)
    
    # Storage for current metrics (thread-safe via GIL)
    current_metrics = {'rms': 0, 'bands': [0]*10, 'bass_level': 0, 'mid_level': 0, 'treble_level': 0,
                       'bass_energy': 0, 'mid_energy': 0, 'treble_energy': 0}
    reading_active = True
    
    # Audio reading thread
    def audio_reader():
        """Background thread to read audio"""
        nonlocal current_metrics, reading_active
        try:
            while reading_active:
                # Read audio chunk
                audio_chunk = get_audio_chunk(sd, samplerate, device_index, duration=0.05)
                
                if audio_chunk is not None:
                    # Analyze audio
                    current_metrics = analyzer.analyze(audio_chunk)
                
                time.sleep(0.001)
        except KeyboardInterrupt:
            pass
        except Exception as e:
            print(f"Error in audio reader: {e}")
            import traceback
            traceback.print_exc()
        finally:
            reading_active = False
    
    # Start audio reading thread as daemon
    thread = threading.Thread(target=audio_reader, daemon=True)
    thread.start()
    
    # Initialize the figure
    visualizer.render(current_metrics)
    
    # Use matplotlib's animation/event loop
    import matplotlib.animation as animation
    
    def update_frame(frame):
        """Called by matplotlib's animation loop"""
        nonlocal current_metrics
        if current_metrics:
            visualizer.render(current_metrics)
        return []
    
    # Create animation that calls update_frame
    fig = plt.gcf()
    anim = animation.FuncAnimation(fig, update_frame, interval=50, blit=False)
    
    # Show with blocking call (matplotlib controls the event loop)
    try:
        plt.show()
    except KeyboardInterrupt:
        pass
    finally:
        reading_active = False
        print("\nVisualization stopped.")
        print("Audio stream closed.")
        plt.close('all')


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Audio Visualizer - Graphics Mode')
    parser.add_argument('--style', choices=['graphics', 'minimal', 'waveform'], 
                       default='graphics',
                       help='Visualization style (default: graphics)')
    
    args = parser.parse_args()
    
    try:
        run_graphics_visualizer(style=args.style)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
