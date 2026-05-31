import numpy as np
from scipy import signal
from scipy.fft import fft

class PhaseCalculator:
    
    @staticmethod
    def fft_phase(ch1_data: np.ndarray, ch2_data: np.ndarray, sample_rate: float, stimulus_freq: float) -> float:
        """Calculates phase difference using FFT at the stimulus frequency bin."""
        if len(ch1_data) == 0 or len(ch2_data) == 0:
            return 0.0
            
        # Apply windowing to reduce leakage
        window = np.hanning(len(ch1_data))
        
        fft1 = fft(ch1_data * window)
        fft2 = fft(ch2_data * window)
        
        # Find the bin corresponding to the stimulus frequency
        bin_idx = int(round(stimulus_freq * len(ch1_data) / sample_rate))
        
        # Ensure we don't go out of bounds
        if bin_idx >= len(fft1) // 2:
            return 0.0
            
        phase_diff = np.angle(fft2[bin_idx]) - np.angle(fft1[bin_idx])
        phase_degrees = np.degrees(phase_diff)
        
        # Normalize to -180 to +180
        phase_degrees = (phase_degrees + 180) % 360 - 180
        
        return phase_degrees

    @staticmethod
    def crosscorrelation_phase(ch1_data: np.ndarray, ch2_data: np.ndarray, sample_rate: float, stimulus_freq: float) -> float:
        """Calculates phase difference using cross-correlation delay."""
        if len(ch1_data) == 0 or len(ch2_data) == 0:
            return 0.0
            
        # Correlate
        correlation = signal.correlate(ch2_data, ch1_data, mode='full')
        
        # Find peak
        delay_samples = np.argmax(correlation) - (len(ch1_data) - 1)
        
        # Convert delay to time, then to phase
        time_delay = delay_samples / sample_rate
        phase_degrees = 360.0 * stimulus_freq * time_delay
        
        # Normalize to -180 to +180
        phase_degrees = (phase_degrees + 180) % 360 - 180
        
        return phase_degrees
