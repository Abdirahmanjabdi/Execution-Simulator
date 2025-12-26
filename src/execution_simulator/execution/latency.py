from abc import ABC, abstractmethod
import random

class LatencyModel(ABC):
    def __init__(self, seed: int):
        self.rng = random.Random(seed)

    @abstractmethod
    def get_latency_ms(self) -> float:
        pass

class ConstantLatencyModel(LatencyModel):
    def __init__(self, seed: int, latency_ms: float):
        super().__init__(seed)
        self.latency_ms = latency_ms

    def get_latency_ms(self) -> float:
        return self.latency_ms

class SpikeLatencyModel(LatencyModel):
    def __init__(self, seed: int, base_latency_ms: float, spike_prob: float, spike_ms: float, jitter_sigma: float = 0.0):
        super().__init__(seed)
        self.base_latency_ms = base_latency_ms
        self.spike_prob = spike_prob
        self.spike_ms = spike_ms
        self.jitter_sigma = jitter_sigma

    def get_latency_ms(self) -> float:
        latency = self.base_latency_ms
        if self.jitter_sigma > 0:
            latency += self.rng.normalvariate(0, self.jitter_sigma)
            latency = max(0, latency) # Clip execution time to be positive
            
        if self.rng.random() < self.spike_prob:
            latency += self.spike_ms
            
        return latency
