#!/usr/bin/env python3
"""Ton für Kinofilme aus Code: Klicks, Geprassel, Wind und Wasser, tiefer Ton, Horn. Nur numpy, keine fremden Aufnahmen.

  import kino_ton as T
  t = T.Spur(10.25); t.klick(1.0); t.prasseln(3, 6.2); t.meer(6.2, 10.25); t.tief(3, 10.25); t.horn(7.6); t.schreibe("ton.wav")
"""
import wave

import numpy as np

SR = 48000


class Spur:
    def __init__(s, sekunden, saat=3):
        s.n = int(sekunden * SR); s.b = np.zeros((s.n, 2)); s.z = np.random.default_rng(saat)

    def dazu(s, start, x, laut=1.0, seite=0.0):
        a = int(start * SR); v = max(0, -a); a = max(0, a); x = x[v:v + max(0, s.n - a)]
        s.b[a:a + len(x)] += (x * laut)[:, None] * [1 - max(0, seite), 1 + min(0, seite)]

    def rauschen(s, dauer, tief, hoch):
        """Rauschen nur zwischen zwei Tonhöhen (Hz), Spitze 1."""
        n = int(dauer * SR); f = np.fft.rfftfreq(n, 1 / SR); x = np.fft.rfft(s.z.normal(0, 1, n))
        x *= 1 / (1 + (tief / np.maximum(f, 1)) ** 4) / (1 + (f / hoch) ** 4); x = np.fft.irfft(x, n); return x / np.abs(x).max()

    def klick(s, start, laut=.8, seite=0.0, hoehe=1.0):
        """Zwei Teile rasten ein: Aufschlag und kurz danach der Schnapper."""
        t = np.arange(int(.09 * SR)) / SR; r = s.rauschen(.09, 1500, 9000)
        k = r * np.exp(-t * 260) + .7 * np.sin(2 * np.pi * 2350 * hoehe * t) * np.exp(-t * 170) + .55 * np.sin(2 * np.pi * 820 * hoehe * t) * np.exp(-t * 90)
        s.dazu(start, k, laut * .5, seite); s.dazu(start + .021, k, laut, seite)

    def prasseln(s, von, bis, je_sekunde=70, laut=.16):
        for x in von + (bis - von) * s.z.beta(1.6, 1.3, int((bis - von) * je_sekunde)):
            s.klick(x, laut * s.z.uniform(.3, 1), s.z.uniform(-.8, .8), s.z.uniform(.7, 1.6))

    def wisch(s, von, bis, laut=.3):
        x = s.rauschen(bis - von, 250, 2600); u = np.linspace(0, 1, len(x)); s.dazu(von, x * np.sin(np.pi * u ** 1.6) ** 2, laut)

    def meer(s, von, bis, laut=.3):
        d = bis - von; t = np.arange(int(d * SR)) / SR
        for seite in (-.7, .7):
            x = s.rauschen(d, 120, 1500) * (.55 + .45 * np.sin(2 * np.pi * t / 3.1 + seite)) + .3 * s.rauschen(d, 2000, 8000) * (.5 + .5 * np.sin(2 * np.pi * t / 2.3 + 2 * seite))
            s.dazu(von, x * np.minimum(1, t / .5), laut, seite)

    def tief(s, von, bis, hz=41, laut=.3):
        t = np.arange(int((bis - von) * SR)) / SR; h = np.minimum(1, t / 1.5)
        s.dazu(von, h * (np.sin(2 * np.pi * hz * t) + .5 * np.sin(2 * np.pi * hz * 2.003 * t) + .25 * np.sin(2 * np.pi * hz * 3.01 * t)) / 1.75, laut)

    def schlag(s, start, laut=.7):
        t = np.arange(int(1.6 * SR)) / SR; s.dazu(start, np.sin(2 * np.pi * (38 * t + 9 * (1 - np.exp(-t * 9)))) * np.exp(-t * 3), laut)

    def horn(s, start, dauer=1.5, laut=.22):
        t = np.arange(int((dauer + .8) * SR)) / SR; h = np.clip(t / .12, 0, 1) * np.clip((dauer + .8 - t) / .8, 0, 1) ** 2
        x = sum(np.sin(2 * np.pi * g * k * t + .3 * np.sin(2 * np.pi * 5 * t)) / k ** 1.3 for g in (110, 138.6, 164.8) for k in range(1, 7)); x = x / np.abs(x).max() * h
        s.dazu(start, x, laut)
        for i, (v, sl) in enumerate(((.23, -.6), (.41, .6), (.67, -.3))): s.dazu(start + v, x, laut * .35 / (i + 1), sl)

    def schreibe(s, pfad, aus=.7):
        x = s.b / max(1e-9, np.abs(s.b).max()) * 1.6; x = np.tanh(x) * .84; n = int(aus * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
        with wave.open(pfad, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
