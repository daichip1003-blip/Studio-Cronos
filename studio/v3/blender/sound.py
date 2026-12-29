"""The sound of the opening film, made from numbers only (no recordings). python sound.py OUT.wav - 10.5 s, 44100 Hz, stereo. Times follow film.py."""
import sys, wave, numpy as np
R = 44100; N = int(10.5 * R); T = np.arange(N) / R; rng = np.random.default_rng(5); L = np.zeros(N); S = np.zeros((2, N))
def env(t0, a, d): t = T - t0; return np.where(t < 0, 0, np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d))
def low(x, f): # soft low-pass by spectrum
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (q / f) ** 4), len(x))
def put(x, pan=0): S[0] += x * (1 - max(pan, 0)); S[1] += x * (1 + min(pan, 0))
def strike(t0, f, amp, d=.5, pan=0): # iron on iron
    x = sum(np.sin(2 * np.pi * f * k * (T - t0)) * a * env(t0, .0015, d / k ** .7) for k, a in ((1, 1), (2.76, .5), (5.40, .28), (8.93, .13))); put(x * amp, pan)
def boom(t0, amp, f=46, d=.8): t = np.maximum(T - t0, 0); put(np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 16)) / 16)) * env(t0, .004, d) * amp)
noise = rng.standard_normal(N); wind = low(noise, 300); wind /= wind.std(); dry = noise - low(noise, 2600); dry = low(dry, 7000); dry /= dry.std()
put(wind * .032 * np.interp(T, [0, 1.6, 3.9, 4.0, 5.0, 5.9, 6.0, 7.9, 8.0, 9.5, 10.5], [.15, .3, .5, 1.7, 2.2, 1.9, .9, 1.3, .15, .7, .5]), .15)
put(dry * .016 * np.interp(T, [0, 3.98, 4.02, 5.95, 6.02, 6.9, 7.95, 8.02, 9.2, 10.5], [0, 0, 1.6, 2., .3, 1.1, 1.3, .05, .8, .6]) * (1 + .6 * np.sin(T * 5.1) * np.sin(T * 1.7)), -.2) # the ears brush each other
def tone(f, pts, amp, pan): put(amp * np.interp(T, *pts) * (np.sin(2 * np.pi * f * T) + .35 * np.sin(4 * np.pi * f * T + .4) + .12 * np.sin(6 * np.pi * f * T)), pan)
def voice(f, t0, t1, t2, amp, pan): # a low choir: many throats, never quite together
    for k in range(5): d = f * (1 + rng.uniform(-.004, .004)); ph = 2 * np.pi * d * T + .5 * np.sin(2 * np.pi * rng.uniform(4.2, 5.4) * T + k); put(amp / 5 * np.interp(T, [t0, t1, t2, 10.5], [0, 1, 1, 0]) * sum(np.sin(h * ph) * a for h, a in ((1, 1), (2, .55), (3, .42), (4, .16), (5, .10))), pan + rng.uniform(-.3, .3))
boom(.10, .20, 52, .6); boom(1.75, 1.0, 34, 1.5); boom(1.78, .4, 70, .25) # the grain meets the earth
for i, t in enumerate(np.linspace(2.05, 3.85, 9)): boom(t, .16 + .03 * i, 58 + 3 * i, .16); strike(t, 300 + 18 * i, .016, .12, (-.4, .4)[i % 2]) # the suns go round
boom(4.0, .8, 41, 1.1); voice(73.4, 3.6, 4.6, 7.8, .10, -.1); voice(110, 4.0, 5.2, 7.8, .07, .2); voice(146.8, 5.0, 6.3, 7.8, .05, 0)
for t, a in ((4.5, .4), (5.0, .5), (5.5, .6), (6.0, .85), (6.67, .5), (7.33, .6)): boom(t, a, 46, .5)
strike(6.02, 196, .10, 1.6, -.3) # the blade
sw = np.interp(T, [6.4, 7.85, 7.98, 8.0], [0, 1, 1, 0]); put(low(noise, 1800) * sw ** 3 * .16, .3)
strike(8.0, 98, .20, 1.6); boom(8.0, .55, 36, 1.2) # still. then the light
for f, a, p in ((73.4, .13, 0), (110, .10, -.3), (146.8, .09, .3), (220, .07, -.2), (293.7, .055, .25), (370, .04, 0)): voice(f, 8.35, 9.55, 10.2, a, p)
boom(9.5, .9, 44, 1.4); strike(9.5, 587, .035, 2.0)
H = int(1.9 * R); room = rng.standard_normal((2, H)) * np.exp(-np.arange(H) / R / .55); size = 2 ** 20 # a wide, empty hall
for c in (0, 1): w = np.fft.irfft(np.fft.rfft(S[c], size) * np.fft.rfft(low(room[c], 3800), size), size)[:N]; S[c] += w / np.abs(w).max() * .34
S *= np.minimum(1, (T[-1] - T) / .5); S = np.tanh(S * 1.15); S *= .82 / np.abs(S).max()
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((S.T * 32767).astype('<i2').tobytes())
print('peak %.2f, loudness by second:' % np.abs(S).max(), ' '.join('%.0f' % (20 * np.log10(np.sqrt((S[:, i * R:(i + 1) * R] ** 2).mean()) + 1e-9)) for i in range(10)))
