"""The sound of the opening film, made from numbers only (no recordings). python sound.py OUT.wav - 13.2 s, 44100 Hz, stereo. Times follow shots.js."""
import sys, wave, numpy as np
R = 44100; N = int(13.2 * R); T = np.arange(N) / R; rng = np.random.default_rng(5); L = np.zeros(N); S = np.zeros((2, N))
def env(t0, a, d): t = T - t0; return np.where(t < 0, 0, np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d))
def low(x, f): # soft low-pass by spectrum
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (q / f) ** 4), len(x))
def put(x, pan=0): S[0] += x * (1 - max(pan, 0)); S[1] += x * (1 + min(pan, 0))
def strike(t0, f, amp, d=.5, pan=0): # iron on iron
    x = sum(np.sin(2 * np.pi * f * k * (T - t0)) * a * env(t0, .0015, d / k ** .7) for k, a in ((1, 1), (2.76, .5), (5.40, .28), (8.93, .13))); put(x * amp, pan)
def boom(t0, amp, f=46, d=.8): t = np.maximum(T - t0, 0); put(np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 16)) / 16)) * env(t0, .004, d) * amp)
noise = rng.standard_normal(N); wind = low(noise, 260); wind /= wind.std()
put(wind * .035 * np.interp(T, [0, 1.6, 3.5, 5.4, 7.5, 9.6, 9.70, 10.1, 11, 13.2], [.2, .7, .9, 1.6, 1.4, 2.6, 0, .15, .8, .3]), .15)
def tone(f, pts, amp, pan): put(amp * np.interp(T, *pts) * (np.sin(2 * np.pi * f * T) + .35 * np.sin(4 * np.pi * f * T + .4) + .12 * np.sin(6 * np.pi * f * T)), pan)
for f, p in ((55, 0), (55.3, .4), (82.4, -.3)): tone(f, ([0, 1, 3.5, 9.55, 9.68, 10.3, 12, 13.2], [0, .6, .8, 1.5, 0, 0, .8, .0]), .055, p)
boom(.16, .30, 60, .5); strike(.16, 1240, .035, 1.2)
for i in range(4): t = 1.75 + .06 + i * .4375; boom(t, .55, 50, .3); strike(t, 210 + 14 * i, .16, .35, (-.3, .3)[i % 2]) # the great teeth
boom(3.5, .5, 40, 1.4)
for i in range(7): strike(3.75 + i * .31, 620, .018, .12, .4)
u, k = 7.55, 0 # the day runs: every tooth comes sooner than the one before
while u < 9.62: strike(u, 480 + 22 * k, .03 + .0016 * k, .07, (-.5, .5)[k % 2]); u += max(.032, .2 * .905 ** k); k += 1
boom(9.68, .95, 38, 1.0); strike(9.68, 118, .22, .9)
for f, a, p in ((220, .055, -.4), (277.2, .045, .35), (329.6, .045, .0), (440, .028, .5), (659.3, .014, -.5)): tone(f, ([0, 10.7, 12.1, 12.6, 13.2], [0, 0, 1, .8, 0]), a, p) # the sun
boom(11.35, .42, 55, 1.2); strike(11.35, 880, .05, 1.6)
H = int(1.9 * R); room = rng.standard_normal((2, H)) * np.exp(-np.arange(H) / R / .55); size = 2 ** 20 # a wide, empty hall
for c in (0, 1): w = np.fft.irfft(np.fft.rfft(S[c], size) * np.fft.rfft(low(room[c], 3800), size), size)[:N]; S[c] += w / np.abs(w).max() * .34
S *= np.minimum(1, (T[-1] - T) / .5); S = np.tanh(S * 1.15); S *= .82 / np.abs(S).max()
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((S.T * 32767).astype('<i2').tobytes())
print('peak %.2f, loudness by second:' % np.abs(S).max(), ' '.join('%.0f' % (20 * np.log10(np.sqrt((S[:, i * R:(i + 1) * R] ** 2).mean()) + 1e-9)) for i in range(13)))
