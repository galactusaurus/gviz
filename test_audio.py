#!/usr/bin/env python3
"""Quick test to verify audio is being captured"""

import sounddevice as sd
import numpy as np

# Test with Stereo Mix (device 16) or default input
print("Testing audio capture...")
print("\nAvailable input devices:")
devices = sd.query_devices()
for i, device in enumerate(devices):
    if isinstance(device, dict) and device['max_input_channels'] > 0:
        print(f"  {i}: {device['name']} (channels: {device['max_input_channels']})")

# Try device 16 (Stereo Mix) first
device_index = 16
print(f"\nAttempting to record from device {device_index} (Stereo Mix)...")

try:
    # Record 2 seconds of audio
    duration = 2
    samplerate = 44100
    print(f"Recording {duration} seconds...")
    
    # Record as int16 (more compatible)
    audio = sd.rec(int(samplerate * duration), samplerate=samplerate, 
                   channels=1, dtype=np.int16, blocking=True, device=device_index)
    
    # Convert to float32 and normalize
    audio = audio.astype(np.float32) / 32768.0
    
    # Analyze the captured audio
    rms = np.sqrt(np.mean(audio ** 2))
    max_level = np.max(np.abs(audio))
    fft = np.abs(np.fft.fft(audio.flatten()))
    
    print(f"\nAudio Statistics:")
    print(f"  RMS Level: {rms:.6f}")
    print(f"  Peak Level: {max_level:.6f}")
    print(f"  FFT Max: {np.max(fft):.2f}")
    print(f"  Audio silence: {'YES (no audio)' if rms < 0.001 else 'NO (audio detected!)'}")
    
except Exception as e:
    print(f"Error: {e}")
    print("\nTrying default input device instead...")
    try:
        audio = sd.rec(int(samplerate * 2), samplerate=samplerate, 
                       channels=1, dtype=np.int16, blocking=True)
        audio = audio.astype(np.float32) / 32768.0
        rms = np.sqrt(np.mean(audio ** 2))
        print(f"RMS Level: {rms:.6f}")
    except Exception as e2:
        print(f"Also failed: {e2}")
