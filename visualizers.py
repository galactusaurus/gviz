#!/usr/bin/env python3
"""
Visualization Layer
Abstract base class and implementations for different visualization styles
"""

from abc import ABC, abstractmethod
import time


class BaseVisualizer(ABC):
    """Abstract base class for audio visualizers"""
    
    @abstractmethod
    def render(self, metrics):
        """
        Render audio metrics
        
        Args:
            metrics: dict with audio metrics from AudioAnalyzer
        
        Returns:
            str: Rendered visualization
        """
        pass


class TextBarVisualizer(BaseVisualizer):
    """Text-based bar visualization"""
    
    def __init__(self, bar_width=40, num_levels=10):
        self.bar_width = bar_width
        self.num_levels = num_levels
        self.level_chars = "▁▂▃▄▅▆▇█"
    
    def render(self, metrics):
        """
        Render audio metrics as text bars
        
        Args:
            metrics: dict with audio metrics
        
        Returns:
            str: Rendered visualization
        """
        if metrics is None:
            return "No audio data"
        
        # Create overall loudness bar
        rms = metrics.get('rms', 0.0)
        normalized = min(rms * 10, 1.0)
        bar_length = int(normalized * self.bar_width)
        bar = "█" * bar_length + "░" * (self.bar_width - bar_length)
        
        # Create frequency range bars
        bass_level = metrics.get('bass_level', 0)
        mid_level = metrics.get('mid_level', 0)
        treble_level = metrics.get('treble_level', 0)
        
        bass_bar = self.level_chars[bass_level] if bass_level > 0 else " "
        mid_bar = self.level_chars[mid_level] if mid_level > 0 else " "
        treble_bar = self.level_chars[treble_level] if treble_level > 0 else " "
        
        # Create spectrum visualization
        bands = metrics.get('bands', [0] * 10)
        freq_viz = " ".join([
            (self.level_chars[min(h, len(self.level_chars)-1)] if h > 0 else " ") 
            for h in bands
        ])
        
        visualization = f"{bar} RMS: {rms:.4f}\n"
        visualization += f"Bass: {bass_bar}  Mid: {mid_bar}  Treble: {treble_bar}  |  Spectrum: {freq_viz}"
        
        return visualization


class SimpleSpectrumVisualizer(BaseVisualizer):
    """Simple spectrum-only visualization"""
    
    def __init__(self):
        self.level_chars = "▁▂▃▄▅▆▇█"
    
    def render(self, metrics):
        """
        Render just the spectrum visualization
        
        Args:
            metrics: dict with audio metrics
        
        Returns:
            str: Rendered visualization
        """
        if metrics is None:
            return "No audio data"
        
        bands = metrics.get('bands', [0] * 10)
        freq_viz = " ".join([
            (self.level_chars[min(h, len(self.level_chars)-1)] if h > 0 else " ") 
            for h in bands
        ])
        
        rms = metrics.get('rms', 0.0)
        return f"Spectrum: {freq_viz} | RMS: {rms:.4f}"


class FullMetricsVisualizer(BaseVisualizer):
    """Full metrics display with all details"""
    
    def render(self, metrics):
        """
        Render full metrics display
        
        Args:
            metrics: dict with audio metrics
        
        Returns:
            str: Rendered visualization
        """
        if metrics is None:
            return "No audio data"
        
        level_chars = "▁▂▃▄▅▆▇█"
        
        rms = metrics.get('rms', 0.0)
        bass_energy = metrics.get('bass_energy', 0.0)
        mid_energy = metrics.get('mid_energy', 0.0)
        treble_energy = metrics.get('treble_energy', 0.0)
        bass_level = metrics.get('bass_level', 0)
        mid_level = metrics.get('mid_level', 0)
        treble_level = metrics.get('treble_level', 0)
        bands = metrics.get('bands', [0] * 10)
        
        bass_bar = level_chars[bass_level] if bass_level > 0 else " "
        mid_bar = level_chars[mid_level] if mid_level > 0 else " "
        treble_bar = level_chars[treble_level] if treble_level > 0 else " "
        
        freq_viz = " ".join([
            (level_chars[min(h, len(level_chars)-1)] if h > 0 else " ") 
            for h in bands
        ])
        
        visualization = f"RMS: {rms:.4f}\n"
        visualization += f"Bass ({bass_energy:.2f}): {bass_bar}  "
        visualization += f"Mid ({mid_energy:.2f}): {mid_bar}  "
        visualization += f"Treble ({treble_energy:.2f}): {treble_bar}\n"
        visualization += f"Spectrum: {freq_viz}"
        
        return visualization


class VisualizerFactory:
    """Factory for creating visualizers"""
    
    _visualizers = {
        'bar': TextBarVisualizer,
        'spectrum': SimpleSpectrumVisualizer,
        'full': FullMetricsVisualizer,
    }
    
    @classmethod
    def create(cls, style='bar', **kwargs):
        """
        Create a visualizer
        
        Args:
            style: str, visualizer style ('bar', 'spectrum', 'full', 'graphics', 'minimal', 'waveform')
            **kwargs: additional arguments passed to visualizer constructor
        
        Returns:
            BaseVisualizer instance
        """
        # Lazy import graphics visualizers to avoid matplotlib dependency for text-only use
        if style in ['graphics', 'minimal', 'waveform']:
            try:
                from graphics_visualizer import GraphicsVisualizer, MinimalGraphicsVisualizer, WaveformVisualizer
                graphics_map = {
                    'graphics': GraphicsVisualizer,
                    'minimal': MinimalGraphicsVisualizer,
                    'waveform': WaveformVisualizer,
                }
                visualizer_class = graphics_map.get(style)
                if visualizer_class is None:
                    raise ValueError(f"Unknown visualizer style: {style}")
                return visualizer_class(**kwargs)
            except ImportError:
                print("Error: matplotlib not installed. Install with: pip install matplotlib")
                raise
        
        visualizer_class = cls._visualizers.get(style)
        if visualizer_class is None:
            raise ValueError(f"Unknown visualizer style: {style}")
        return visualizer_class(**kwargs)
    
    @classmethod
    def register(cls, style, visualizer_class):
        """
        Register a custom visualizer
        
        Args:
            style: str, visualizer style name
            visualizer_class: BaseVisualizer subclass
        """
        cls._visualizers[style] = visualizer_class
