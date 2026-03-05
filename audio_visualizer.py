#!/usr/bin/env python3
"""
Audio Stream Visualizer
Detects operating system, reads audio stream, and generates text-based visualization
"""

import platform
import sys
import numpy as np
import time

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


def audio_to_bar_visualization(audio_chunk, bar_width=40, num_levels=10, samplerate=44100):
    """
    Convert audio chunk to bar visualization with bass emphasis
    
    DEPRECATED: Use AudioAnalyzer and VisualizerFactory instead
    
    Args:
        audio_chunk: numpy array of audio samples
        bar_width: Width of the visualization bar
        num_levels: Number of intensity levels
        samplerate: Sample rate in Hz (default 44100)
    
    Returns:
        String representation of the visualization
    """
    analyzer = AudioAnalyzer(samplerate)
    metrics = analyzer.analyze(audio_chunk)
    visualizer = VisualizerFactory.create('bar', bar_width=bar_width, num_levels=num_levels)
    return visualizer.render(metrics)



def main():
    """Main function"""
    print("=" * 50)
    print("Audio Stream Visualizer")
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
    print(f"Press Ctrl+C to stop\n")
    
    # Create analyzer and visualizer
    analyzer = AudioAnalyzer(samplerate)
    visualizer = VisualizerFactory.create('bar')
    
    # Main visualization loop
    try:
        while True:
            # Read audio chunk
            audio_chunk = get_audio_chunk(sd, samplerate, device_index, duration=0.05)
            
            if audio_chunk is not None:
                # Analyze audio
                metrics = analyzer.analyze(audio_chunk)
                
                # Generate visualization
                visualization = visualizer.render(metrics)
                
                # Clear screen and display
                print("\033[2J\033[H", end="")  # Clear screen (works on most terminals)
                print(visualization)
                print(f"\nTimestamp: {time.strftime('%H:%M:%S')}")
                
            time.sleep(0.01)  # Small delay to prevent excessive CPU usage
            
    except KeyboardInterrupt:
        print("\n\nVisualization stopped.")
    finally:
        print("Audio stream closed.")


if __name__ == "__main__":
    main()
