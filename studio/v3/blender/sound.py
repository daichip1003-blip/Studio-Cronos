"""The sound of the opening film, made from numbers only (no recordings). python sound.py OUT.wav - 13.5 s, 44100 Hz, stereo. Times follow story.py: the earth, a year ticking by, the harvest going once round, silence, the light."""
import sys, wave, numpy as np
R = 44100; E = 13.5; N = int(E * R); T = np.arange(N) / R; rng = np.random.default_rng(5); L = np.zeros(N); S = np.zeros((2, N))
def env(t0, a, d): t = T - t0; return np.where(t < 0, 0, np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d))
def low(x, f): # soft low-pass by spectrum
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (q / f) ** 4), len(x))
def put(x, pan=0): S[0] += x * (1 - max(pan, 0)); S[1] += x * (1 + min(pan, 0))
def strike(t0, f, amp, d=.5, pan=0): # iron on iron
    x = sum(np.sin(2 * np.pi * f * k * (T - t0)) * a * env(t0, .0015, d / k ** .7) for k, a in ((1, 1), (2.76, .5), (5.40, .28), (8.93, .13))); put(x * amp, pan)
def boom(t0, amp, f=46, d=.8): t = np.maximum(T - t0, 0); put(np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 16)) / 16)) * env(t0, .004, d) * amp)
noise = rng.standard_normal(N); wind = low(noise, 300); wind /= wind.std(); dry = noise - low(noise, 2600); dry = low(dry, 7000); dry /= dry.std()
put(wind * .032 * np.interp(T, [0, 1.0, 3.6, 4.45, 4.5, 5.6, 6.4, 8.3, 8.55, 9.7, 11.2, E], [.2, .3, .5, 1.1, 1.6, 2.2, 1.7, 1.5, .15, .25, .8, .5]), .15)
put(dry * .016 * np.interp(T, [0, 1.0, 1.02, 1.5, 1.75, 3.9, 4.4, 4.5, 6.4, 8.3, 8.6, 11.2, E], [0, 0, 1.7, .6, 0, 0, 1.2, 1.6, 1.9, .9, .05, .5, .4]) * (1 + .6 * np.sin(T * 5.1) * np.sin(T * 1.7)), -.2) # loose earth on the grain, then the ears brushing each other
def tone(f, pts, amp, pan): put(amp * np.interp(T, *pts) * (np.sin(2 * np.pi * f * T) + .35 * np.sin(4 * np.pi * f * T + .4) + .12 * np.sin(6 * np.pi * f * T)), pan)
def voice(f, t0, t1, t2, amp, pan): # a low choir: many throats, never quite together
    for k in range(5): d = f * (1 + rng.uniform(-.004, .004)); ph = 2 * np.pi * d * T + .5 * np.sin(2 * np.pi * rng.uniform(4.2, 5.4) * T + k); put(amp / 5 * np.interp(T, [t0, t1, t2, E], [0, 1, 1, 0]) * sum(np.sin(h * ph) * a for h, a in ((1, 1), (2, .55), (3, .42), (4, .16), (5, .10))), pan + rng.uniform(-.3, .3))
boom(.92, .9, 36, .8); boom(.94, .35, 74, .2) # the grain meets the earth
for t, a in ((1.12, .16), (1.24, .12), (1.38, .10)): boom(t, a, 62, .14)
for i, t in enumerate(np.linspace(1.85, 4.3, 13)): boom(t, .14 + .022 * i, 56 + 2.5 * i, .16); strike(t, 300 + 14 * i, .020, .12, (-.4, .4)[i % 2]) # the shadow goes round like a hand: twelve steps
voice(73.4, 3.6, 5.0, 8.1, .10, -.1); voice(110, 4.4, 5.5, 8.1, .07, .2); voice(146.8, 5.2, 6.3, 8.1, .05, 0)
for t, a in ((4.5, .8), (5.0, .45), (5.5, .55), (6.0, .65)): boom(t, a, 41 if a > .7 else 46, .6) # the rings spread
rumble = low(noise, 120); put(rumble / rumble.std() * np.interp(T, [6.15, 6.6, 6.75, 7.2], [0, .10, .10, 0])); strike(6.72, 131, .16, 1.2) # iron rises out of the field
go = np.clip((T - 6.72) / 1.62, 0, 1); go = go * go * (3 - 2 * go); sweep = low(noise, 1500) * np.interp(T, [6.7, 7.2, 7.75, 8.36], [0, .8, .9, 0]); side = np.sin(2 * np.pi * go) * .75
S[0] += sweep * .24 * (1 - np.maximum(side, 0)); S[1] += sweep * .24 * (1 + np.minimum(side, 0)) # once round, clockwise, heard from right to left
for t, a in ((6.72, .7), (7.3, .5), (7.8, .5)): boom(t, a, 46, .5)
strike(8.36, 98, .22, 1.6); boom(8.36, .6, 36, .8) # still
tone(587.3, ([8.5, 9.1, 9.9, 10.8], [0, 1, .7, 0]), .012, 0); voice(73.4, 8.6, 9.6, 10.4, .05, 0) # one grain is left
for f, a, p in ((73.4, .13, 0), (110, .10, -.3), (146.8, .09, .3), (220, .07, -.2), (293.7, .055, .25), (370, .04, 0)): voice(f, 9.7, 11.3, 12.1, a, p) # the light
boom(11.3, .9, 44, 1.4); strike(11.3, 587, .035, 2.0) # the name
H = int(1.9 * R); room = rng.standard_normal((2, H)) * np.exp(-np.arange(H) / R / .55); size = 2 ** 20 # a wide, empty hall
for c in (0, 1): w = np.fft.irfft(np.fft.rfft(S[c], size) * np.fft.rfft(low(room[c], 3800), size), size)[:N]; S[c] += w / np.abs(w).max() * .34
S *= np.minimum(1, (T[-1] - T) / 1.0); S = np.tanh(S * 1.15); S *= .82 / np.abs(S).max()
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((S.T * 32767).astype('<i2').tobytes())
print('peak %.2f, loudness by second:' % np.abs(S).max(), ' '.join('%.0f' % (20 * np.log10(np.sqrt((S[:, i * R:(i + 1) * R] ** 2).mean()) + 1e-9)) for i in range(13)))
