#!/usr/bin/env python3
"""
Audio Analysis Module
Handles audio data processing and analysis
"""

import numpy as np


class AudioAnalyzer:
    """Analyzes audio data and extracts metrics"""
    
    def __init__(self, samplerate=44100):
        self.samplerate = samplerate
    
    def analyze(self, audio_chunk):
        """
        Analyze audio chunk and return metrics
        
        Args:
            audio_chunk: numpy array of audio samples
        
        Returns:
            dict with audio metrics (rms, bass_energy, mid_energy, treble_energy, bands)
        """
        if audio_chunk is None or len(audio_chunk) == 0:
            return self._empty_metrics()
        
        metrics = {}
        
        # Calculate RMS
        metrics['rms'] = np.sqrt(np.mean(audio_chunk ** 2))
        
        # Analyze frequency content
        windowed_chunk = audio_chunk * np.hanning(len(audio_chunk))
        fft = np.abs(np.fft.fft(windowed_chunk))
        fft = fft[:len(fft)//2]
        
        # Normalize FFT
        fft = fft / np.max(fft) if np.max(fft) > 0 else fft
        
        # Calculate frequency resolution
        freq_resolution = self.samplerate / len(windowed_chunk)
        
        # Define frequency ranges
        bass_limit = max(1, int(250 / freq_resolution))
        mid_limit = max(bass_limit + 1, int(2000 / freq_resolution))
        
        # Extract frequency band energies
        metrics['bass_energy'] = np.sum(fft[1:bass_limit]) if bass_limit > 1 else 0
        metrics['mid_energy'] = np.sum(fft[bass_limit:mid_limit]) if mid_limit > bass_limit else 0
        metrics['treble_energy'] = np.sum(fft[mid_limit:]) if mid_limit < len(fft) else 0
        
        # Calculate band levels (0-8)
        total_energy = metrics['bass_energy'] + metrics['mid_energy'] + metrics['treble_energy']
        if total_energy > 0:
            metrics['bass_level'] = min(int((metrics['bass_energy'] / total_energy) * 8), 8)
            metrics['mid_level'] = min(int((metrics['mid_energy'] / total_energy) * 8), 8)
            metrics['treble_level'] = min(int((metrics['treble_energy'] / total_energy) * 8), 8)
        else:
            metrics['bass_level'] = metrics['mid_level'] = metrics['treble_level'] = 0
        
        # Extract frequency bands for spectrum
        num_bands = 10
        band_size = max(1, len(fft) // num_bands)
        bands = []
        
        for i in range(num_bands):
            start_idx = i * band_size
            end_idx = min((i + 1) * band_size, len(fft))
            if start_idx < len(fft):
                band_energy = np.mean(fft[start_idx:end_idx])
                band_height = min(int(np.log1p(band_energy * 20) * 1.5), 10)
            else:
                band_height = 0
            bands.append(band_height)
        
        metrics['bands'] = bands
        return metrics
    
    def _empty_metrics(self):
        """Return empty metrics dict"""
        return {
            'rms': 0.0,
            'bass_energy': 0.0,
            'mid_energy': 0.0,
            'treble_energy': 0.0,
            'bass_level': 0,
            'mid_level': 0,
            'treble_level': 0,
            'bands': [0] * 10
        }
