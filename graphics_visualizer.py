#!/usr/bin/env python3
"""
Graphics Visualization Module
Uses matplotlib for fancy real-time audio visualization
"""

import numpy as np
import matplotlib.pyplot as plt
from visualizers import BaseVisualizer


class GraphicsVisualizer(BaseVisualizer):
    """Real-time graphical visualization using matplotlib"""
    
    def __init__(self, fig_size=(12, 6)):
        self.fig_size = fig_size
        self.fig = None
        self.axes = None
        self.initialized = False
        
    def _init_figure(self):
        """Initialize matplotlib figure and axes (lazy initialization)"""
        if self.initialized:
            return
        
        plt.close('all')  # Close any existing figures
        self.fig, self.axes = plt.subplots(2, 2, figsize=self.fig_size)
        self.fig.suptitle('Audio Visualizer', fontsize=16, fontweight='bold')
        
        # RMS Level Bar (top-left)
        ax_rms = self.axes[0, 0]
        ax_rms.set_xlim(0, 1)
        ax_rms.set_ylim(0, 1)
        ax_rms.set_title('RMS Level', fontweight='bold')
        ax_rms.set_xlabel('Amplitude')
        self.rms_bar = ax_rms.barh([0], [0], color='cyan', height=0.5)
        ax_rms.set_yticks([])
        self.ax_rms = ax_rms
        
        # Frequency Bands (top-right)
        ax_spectrum = self.axes[0, 1]
        ax_spectrum.set_title('Frequency Spectrum', fontweight='bold')
        ax_spectrum.set_xlabel('Frequency Band')
        ax_spectrum.set_ylabel('Energy')
        ax_spectrum.set_ylim(0, 10)
        self.spectrum_bars = ax_spectrum.bar(range(10), [0]*10, color='lime', alpha=0.7)
        ax_spectrum.set_xticks(range(10))
        ax_spectrum.set_xticklabels([f'B{i}' for i in range(10)], fontsize=8)
        
        # Bass/Mid/Treble (bottom-left)
        ax_freq = self.axes[1, 0]
        ax_freq.set_title('Frequency Ranges', fontweight='bold')
        ax_freq.set_ylim(0, 10)
        self.freq_bars = ax_freq.bar(['Bass', 'Mid', 'Treble'], [0, 0, 0], 
                                      color=['#FF6B6B', '#FFA500', '#4ECDC4'], alpha=0.8)
        ax_freq.set_ylabel('Energy Level')
        
        # Metrics Display (bottom-right)
        ax_metrics = self.axes[1, 1]
        ax_metrics.axis('off')
        self.metrics_text = ax_metrics.text(0.1, 0.9, '', fontsize=11, 
                                           verticalalignment='top', family='monospace',
                                           transform=ax_metrics.transAxes)
        
        plt.tight_layout()
        self.initialized = True
    
    def render(self, metrics):
        """
        Render audio metrics graphically
        
        Args:
            metrics: dict with audio metrics from AudioAnalyzer
        
        Returns:
            None (updates figure in place)
        """
        if metrics is None:
            return
        
        # Initialize figure on first render
        if not self.initialized:
            self._init_figure()
        
        try:
            # Update RMS bar
            rms = metrics.get('rms', 0.0)
            self.rms_bar[0].set_width(min(rms * 5, 1.0))
            
            # Update spectrum bars
            bands = metrics.get('bands', [0] * 10)
            for i, (bar, height) in enumerate(zip(self.spectrum_bars, bands)):
                bar.set_height(height)
            
            # Update frequency range bars
            bass_level = metrics.get('bass_level', 0) * 1.25
            mid_level = metrics.get('mid_level', 0) * 1.25
            treble_level = metrics.get('treble_level', 0) * 1.25
            
            self.freq_bars[0].set_height(bass_level)
            self.freq_bars[1].set_height(mid_level)
            self.freq_bars[2].set_height(treble_level)
            
            # Update metrics display
            bass_energy = metrics.get('bass_energy', 0.0)
            mid_energy = metrics.get('mid_energy', 0.0)
            treble_energy = metrics.get('treble_energy', 0.0)
            
            metrics_str = f"""
Real-Time Audio Metrics
━━━━━━━━━━━━━━━━━━━━━━
RMS Level:      {rms:.4f}

Frequency Bands:
  Bass (20-250Hz):     {bass_level/1.25:.2f}
  Mid (250-2kHz):      {mid_level/1.25:.2f}
  Treble (2kHz+):      {treble_level/1.25:.2f}

Raw Energy:
  Bass:        {bass_energy:.3f}
  Mid:         {mid_energy:.3f}
  Treble:      {treble_energy:.3f}
"""
            self.metrics_text.set_text(metrics_str)
            
            # Redraw
            if self.fig:
                self.fig.canvas.draw_idle()
        except Exception as e:
            print(f"Error in render: {e}")


class MinimalGraphicsVisualizer(BaseVisualizer):
    """Minimal graphical visualization - just spectrum bars"""
    
    def __init__(self):
        self.fig = None
        self.ax = None
        self.bars = None
        self.initialized = False
        
    def _init_figure(self):
        """Initialize figure (lazy initialization)"""
        if self.initialized:
            return
        
        plt.close('all')
        self.fig, self.ax = plt.subplots(figsize=(12, 4))
        self.fig.suptitle('Audio Frequency Spectrum', fontsize=14, fontweight='bold')
        
        self.bars = self.ax.bar(range(10), [0]*10, color='cyan', alpha=0.8)
        self.ax.set_xlabel('Frequency Band', fontsize=11)
        self.ax.set_ylabel('Energy Level', fontsize=11)
        self.ax.set_ylim(0, 10)
        self.ax.set_xticks(range(10))
        self.ax.set_xticklabels([f'Band {i}' for i in range(10)])
        
        plt.tight_layout()
        self.initialized = True
    
    def render(self, metrics):
        """Render minimal spectrum visualization"""
        if metrics is None:
            return
        
        if not self.initialized:
            self._init_figure()
        
        try:
            bands = metrics.get('bands', [0] * 10)
            for bar, height in zip(self.bars, bands):
                bar.set_height(height)
            
            if self.fig:
                self.fig.canvas.draw_idle()
        except Exception as e:
            print(f"Error in render: {e}")


class WaveformVisualizer(BaseVisualizer):
    """Waveform visualization with real-time audio display"""
    
    def __init__(self, waveform_size=1024):
        self.fig = None
        self.ax_wave = None
        self.ax_spectrum = None
        self.line = None
        self.spectrum_bars = None
        self.waveform_size = waveform_size
        self.waveform_data = np.zeros(waveform_size)
        self.initialized = False
        
    def _init_figure(self):
        """Initialize figure (lazy initialization)"""
        if self.initialized:
            return
        
        plt.close('all')
        self.fig, (self.ax_wave, self.ax_spectrum) = plt.subplots(2, 1, figsize=(12, 8))
        self.fig.suptitle('Audio Waveform & Spectrum', fontsize=14, fontweight='bold')
        
        # Waveform plot
        self.ax_wave.set_title('Waveform', fontweight='bold')
        self.ax_wave.set_xlabel('Time')
        self.ax_wave.set_ylabel('Amplitude')
        self.ax_wave.set_ylim(-1, 1)
        self.line, = self.ax_wave.plot([], [], lw=2, color='lime')
        
        # Spectrum plot
        self.ax_spectrum.set_title('Frequency Spectrum', fontweight='bold')
        self.ax_spectrum.set_xlabel('Frequency Band')
        self.ax_spectrum.set_ylabel('Energy')
        self.ax_spectrum.set_ylim(0, 10)
        self.spectrum_bars = self.ax_spectrum.bar(range(10), [0]*10, color='orange', alpha=0.8)
        self.ax_spectrum.set_xticks(range(10))
        self.ax_spectrum.set_xticklabels([f'B{i}' for i in range(10)])
        
        plt.tight_layout()
        self.initialized = True
    
    def render(self, metrics):
        """Render waveform and spectrum visualization"""
        if metrics is None:
            return
        
        if not self.initialized:
            self._init_figure()
        
        try:
            # Update spectrum
            bands = metrics.get('bands', [0] * 10)
            for bar, height in zip(self.spectrum_bars, bands):
                bar.set_height(height)
            
            # Update waveform (simulate with RMS variations)
            rms = metrics.get('rms', 0.0)
            bass_level = metrics.get('bass_level', 0) / 8.0
            
            # Create pseudo-waveform based on metrics
            self.waveform_data = np.roll(self.waveform_data, -10)
            # Add variation based on bass level for visual interest
            self.waveform_data[-10:] = np.sin(np.linspace(0, 2*np.pi, 10)) * bass_level * 0.5
            
            self.line.set_data(range(len(self.waveform_data)), self.waveform_data)
            self.ax_wave.set_xlim(0, len(self.waveform_data))
            
            if self.fig:
                self.fig.canvas.draw_idle()
        except Exception as e:
            print(f"Error in render: {e}")
