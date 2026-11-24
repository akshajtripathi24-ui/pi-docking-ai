"""A tiny neural network: the AI pilot's "brain".

8 senses go in, they're mixed by a layer of "hidden" neurons (12 unless you change it), and 3 thruster
controls come out. Each connection has a weight (a number). Learning = finding good weights.
There's no training data: evolution tries random changes and keeps the pilots that dock best.
"""
import math
import random

INPUTS, OUTPUTS = 8, 3
HIDDEN = 12
SENSE_NAMES = ["Left/right of port", "Below the port", "Sideways speed", "Up/down speed",
               "Tilt (sin)", "Tilt (cos)", "Spin", "Fuel"]
CONTROL_NAMES = ["Main thrusters", "Side thrusters", "Turn thrusters"]


def size(hidden=HIDDEN):
    return (INPUTS + 1) * hidden + (hidden + 1) * OUTPUTS     # +1 for each neuron's "bias"


class Brain:
    def __init__(self, weights=None, hidden=HIDDEN, rng=random):
        self.hidden = hidden
        self.w = list(weights) if weights is not None else [rng.gauss(0, 0.5) for _ in range(size(hidden))]

    def think(self, senses, show=None):
        """Senses in, thruster controls (each -1 to 1) out. If show is a list, the hidden neurons are put in it."""
        w, k = self.w, 0
        hidden = []
        for _ in range(self.hidden):
            total = w[k + INPUTS]                               # the bias
            for i in range(INPUTS):
                total += w[k + i] * senses[i]
            hidden.append(math.tanh(total))
            k += INPUTS + 1
        out = []
        for _ in range(OUTPUTS):
            total = w[k + self.hidden]
            for i in range(self.hidden):
                total += w[k + i] * hidden[i]
            out.append(math.tanh(total))
            k += self.hidden + 1
        if show is not None:
            show.extend(hidden)
        return out

    def child(self, other=None, rate=0.15, amount=0.3, rng=random):
        """A new brain: mixed with another parent (if given), plus a few random changes (mutations)."""
        w = self.w if other is None else [a if rng.random() < 0.5 else b for a, b in zip(self.w, other.w)]
        return Brain([x + rng.gauss(0, amount) if rng.random() < rate else x for x in w], self.hidden)
