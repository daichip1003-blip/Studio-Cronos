"""The sound of the opening film, made from numbers only (no recordings). python sound.py OUT.wav - 14.4 s, 44100 Hz, stereo. Times follow REEL in ages.py: dawn, meadow, one ear on the earth, the field, the night of lamps, the harvest, dawn again."""
import sys, wave, numpy as np
R = 44100; E = 14.4; N = int(E * R); T = np.arange(N) / R; rng = np.random.default_rng(5); L = np.zeros(N); S = np.zeros((2, N))
def env(t0, a, d): t = T - t0; return np.where(t < 0, 0, np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d))
def low(x, f): # soft low-pass by spectrum
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (q / f) ** 4), len(x))
def put(x, pan=0): S[0] += x * (1 - max(pan, 0)); S[1] += x * (1 + min(pan, 0))
def strike(t0, f, amp, d=.5, pan=0): # iron on iron
    x = sum(np.sin(2 * np.pi * f * k * (T - t0)) * a * env(t0, .0015, d / k ** .7) for k, a in ((1, 1), (2.76, .5), (5.40, .28), (8.93, .13))); put(x * amp, pan)
def boom(t0, amp, f=46, d=.8): t = np.maximum(T - t0, 0); put(np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 16)) / 16)) * env(t0, .004, d) * amp)
noise = rng.standard_normal(N); wind = low(noise, 300); wind /= wind.std(); dry = noise - low(noise, 2600); dry = low(dry, 7000); dry /= dry.std()
put(wind * .030 * np.interp(T, [0, 1.8, 2.05, 3.6, 3.75, 5.3, 5.5, 7.1, 7.3, 9.1, 9.3, 11.0, 11.12, 12.5, E], [.25, .5, 1.5, 1.4, .5, .5, 1.8, 1.6, .5, .5, 1.4, 1.1, .1, .5, .3]), .12)
put(dry * .015 * np.interp(T, [0, 1.95, 2.05, 3.6, 3.7, 5.35, 5.45, 7.1, 7.2, 9.15, 9.25, 11.0, 11.1, E], [0, 0, .7, .6, .1, .15, 1.9, 1.7, .15, .1, 1.2, .9, 0, .05]) * (1 + .6 * np.sin(T * 5.1) * np.sin(T * 1.7)), -.2)   # grass, then ears brushing each other
def tone(f, pts, amp, pan): put(amp * np.interp(T, *pts) * (np.sin(2 * np.pi * f * T) + .35 * np.sin(4 * np.pi * f * T + .4) + .12 * np.sin(6 * np.pi * f * T)), pan)
def voice(f, t0, t1, t2, amp, pan): # a low choir: many throats, never quite together
    for k in range(5): d = f * (1 + rng.uniform(-.004, .004)); ph = 2 * np.pi * d * T + .5 * np.sin(2 * np.pi * rng.uniform(4.2, 5.4) * T + k); put(amp / 5 * np.interp(T, [t0, t1, t2, E], [0, 1, 1, 0]) * sum(np.sin(h * ph) * a for h, a in ((1, 1), (2, .55), (3, .42), (4, .16), (5, .10))), pan + rng.uniform(-.3, .3))
def drop(t0, amp, f=900, pan=0): t = np.maximum(T - t0, 0); put(np.sin(2 * np.pi * (f * t + 420 * t * t * 9)) * env(t0, .002, .035) * amp, pan)   # water lets go of a leaf
def bird(t0, f, amp, pan):
    for q in range(int(rng.integers(2, 5))): a = t0 + q * rng.uniform(.085, .12); t = np.clip(T - a, 0, .07); put(np.sin(2 * np.pi * (f * t + 900 * np.sin(t * 60) / 60)) * env(a, .012, .022) * amp, pan)
drop(.62, .20, 820, -.2); drop(1.38, .13, 1040, .3)
voice(110, 0, 1.6, 3.4, .05, 0); voice(164.8, .8, 2.2, 3.4, .035, .2)   # dawn
for t, f, p in ((2.15, 3300, -.6), (2.5, 4100, .5), (2.95, 3600, -.2), (3.25, 4400, .7)): bird(t, f, .018, p)
boom(2.0, .30, 52, .5); boom(3.67, .34, 46, .5); strike(3.7, 440, .012, .9, -.2)
voice(98, 3.6, 4.8, 6.9, .07, -.1); voice(146.8, 4.2, 5.4, 6.9, .05, .2)   # somebody looks
for q, t in enumerate(np.arange(5.42, 7.1, .42)): boom(t, .42 - .03 * q, 44, .3)   # steps through the field
voice(73.4, 5.2, 6.4, 8.9, .08, 0); boom(7.17, .5, 41, .9)
for q in range(46): t = 7.45 + 1.65 * (q / 46) ** .8 + rng.uniform(-.03, .03); strike(t, (587.3, 740, 880, 1174.7, 1480)[int(rng.integers(0, 5))] * (1 if q % 3 else .5), rng.uniform(.004, .011), .5, rng.uniform(-.8, .8))   # one lamp after the other
for f, a, p in ((146.8, .08, -.2), (185, .06, .25), (220, .05, 0)): voice(f, 7.3, 8.7, 10.2, a, p)
boom(9.17, .5, 41, .8); strike(9.42, 131, .11, 1.3); strike(9.44, 523, .018, 1.1, .3); voice(98, 9.0, 9.9, 10.8, .08, 0)   # iron, laid down
drop(11.16, .22, 760, 0)   # and the same leaf again
for f, a, p in ((73.4, .13, 0), (110, .10, -.3), (146.8, .09, .3), (220, .07, -.2), (293.7, .055, .25), (370, .04, 0)): voice(f, 10.9, 11.7, 13.0, a, p)
boom(11.25, .9, 44, 1.4); strike(11.25, 587, .030, 2.0)   # the name
H = int(1.9 * R); room = rng.standard_normal((2, H)) * np.exp(-np.arange(H) / R / .55); size = 2 ** 20 # a wide, empty hall
for c in (0, 1): w = np.fft.irfft(np.fft.rfft(S[c], size) * np.fft.rfft(low(room[c], 3800), size), size)[:N]; S[c] += w / np.abs(w).max() * .34
S *= np.minimum(1, (T[-1] - T) / 1.0); S = np.tanh(S * 1.15); S *= .82 / np.abs(S).max()
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((S.T * 32767).astype('<i2').tobytes())
print('peak %.2f, loudness by second:' % np.abs(S).max(), ' '.join('%.0f' % (20 * np.log10(np.sqrt((S[:, i * R:(i + 1) * R] ** 2).mean()) + 1e-9)) for i in range(14)))
