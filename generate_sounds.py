"""Generate WAV sound effects for the notepad app."""
import wave
import struct
import math
import os
import random

SAMPLE_RATE = 44100
SOUNDS_DIR = os.path.join(os.path.dirname(__file__), "sounds")


def write_wav(filename, samples, sample_rate=SAMPLE_RATE):
    os.makedirs(SOUNDS_DIR, exist_ok=True)
    path = os.path.join(SOUNDS_DIR, filename)
    with wave.open(path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        for s in samples:
            s = max(-1.0, min(1.0, s))
            f.writeframes(struct.pack("<h", int(s * 32767)))


def sine(freq, duration, volume=0.8, decay=0.0):
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        env = volume * math.exp(-decay * t)
        samples.append(env * math.sin(2 * math.pi * freq * t))
    return samples


def noise(duration, volume=0.5, decay=0.0):
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        env = volume * math.exp(-decay * t)
        samples.append(env * (random.random() * 2 - 1))
    return samples


def sweep(freq_start, freq_end, duration, volume=0.8, decay=0.0):
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        frac = i / n
        freq = freq_start + (freq_end - freq_start) * frac
        env = volume * math.exp(-decay * t)
        samples.append(env * math.sin(2 * math.pi * freq * t))
    return samples


def mix(*tracks):
    length = max(len(t) for t in tracks)
    result = [0.0] * length
    for track in tracks:
        for i, s in enumerate(track):
            result[i] += s
    peak = max(abs(s) for s in result) or 1.0
    return [s / peak * 0.9 for s in result]


def concat(*tracks):
    result = []
    for t in tracks:
        result.extend(t)
    return result


def generate_boom():
    low = sine(55, 0.6, 0.9, decay=3.0)
    rumble = noise(0.6, 0.4, decay=4.0)
    thump = sine(35, 0.6, 0.7, decay=5.0)
    write_wav("boom.wav", mix(low, rumble, thump))


def generate_crash():
    n = noise(0.8, 0.9, decay=3.5)
    hit = sine(200, 0.1, 0.6, decay=15.0)
    write_wav("crash.wav", mix(n, hit))


def generate_bang():
    attack = noise(0.05, 1.0, decay=30.0)
    body = sine(80, 0.3, 0.8, decay=6.0)
    write_wav("bang.wav", mix(attack, body))


def generate_ding():
    bell = sine(1200, 0.8, 0.7, decay=3.0)
    harmonic = sine(2400, 0.8, 0.3, decay=4.0)
    harmonic2 = sine(3600, 0.8, 0.15, decay=5.0)
    write_wav("ding.wav", mix(bell, harmonic, harmonic2))


def generate_ping():
    tone = sine(1800, 0.3, 0.7, decay=6.0)
    h = sine(3600, 0.3, 0.2, decay=8.0)
    write_wav("ping.wav", mix(tone, h))


def generate_alert():
    t1 = sine(800, 0.15, 0.7)
    t2 = sine(600, 0.15, 0.7)
    pattern = concat(t1, t2, t1, t2, t1)
    write_wav("alert.wav", pattern)


def generate_warn():
    s = sweep(600, 300, 0.5, 0.7, decay=1.5)
    write_wav("warn.wav", s)


def generate_error():
    t1 = sine(250, 0.15, 0.7)
    gap = [0.0] * int(SAMPLE_RATE * 0.05)
    t2 = sine(200, 0.25, 0.7)
    write_wav("error.wav", concat(t1, gap, t2))


def generate_tada():
    n1 = sine(523, 0.15, 0.6, decay=2.0)  # C5
    n2 = sine(659, 0.15, 0.6, decay=2.0)  # E5
    n3 = sine(784, 0.15, 0.6, decay=2.0)  # G5
    n4 = sine(1047, 0.4, 0.8, decay=1.5)  # C6
    gap = [0.0] * int(SAMPLE_RATE * 0.03)
    write_wav("tada.wav", concat(n1, gap, n2, gap, n3, gap, n4))


def generate_wow():
    s = sweep(200, 1200, 0.5, 0.7, decay=1.0)
    s2 = sweep(1200, 400, 0.4, 0.5, decay=2.0)
    write_wav("wow.wav", concat(s, s2))


def generate_oops():
    s = sweep(800, 200, 0.4, 0.7, decay=2.0)
    write_wav("oops.wav", s)


def generate_beep():
    tone = sine(1000, 0.2, 0.7, decay=2.0)
    write_wav("beep.wav", tone)


def generate_buzz():
    samples = []
    n = int(SAMPLE_RATE * 0.4)
    for i in range(n):
        t = i / SAMPLE_RATE
        env = 0.6 * math.exp(-2.0 * t)
        # Square-ish wave for buzzy tone
        val = math.sin(2 * math.pi * 150 * t)
        val = 1.0 if val > 0 else -1.0
        samples.append(env * val)
    write_wav("buzz.wav", samples)


def generate_pop():
    attack = sine(400, 0.01, 0.9)
    body = sine(180, 0.08, 0.7, decay=20.0)
    write_wav("pop.wav", concat(attack, body))


def generate_whoosh():
    s = sweep(100, 2000, 0.3, 0.3, decay=1.0)
    n = noise(0.4, 0.5, decay=4.0)
    write_wav("whoosh.wav", mix(s, n))


# --- 10 new sounds ---

def generate_splash():
    n = noise(0.6, 0.8, decay=3.0)
    bubble = sine(500, 0.6, 0.2, decay=5.0)
    low = sine(120, 0.3, 0.3, decay=4.0)
    write_wav("splash.wav", mix(n, bubble, low))


def generate_zap():
    s = sweep(3000, 100, 0.25, 0.8, decay=4.0)
    crackle = noise(0.1, 0.3, decay=15.0)
    write_wav("zap.wav", mix(s, crackle))


def generate_honk():
    # Nasal square wave
    samples = []
    n = int(SAMPLE_RATE * 0.35)
    for i in range(n):
        t = i / SAMPLE_RATE
        env = 0.7 if t < 0.3 else 0.7 * math.exp(-10 * (t - 0.3))
        val = math.sin(2 * math.pi * 220 * t)
        val = max(-0.6, min(0.6, val * 3))  # clipped sine = nasal
        samples.append(env * val)
    write_wav("honk.wav", samples)


def generate_click():
    samples = []
    n = int(SAMPLE_RATE * 0.03)
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-150 * t)
        samples.append(0.9 * env * math.sin(2 * math.pi * 2000 * t))
    write_wav("click.wav", samples)


def generate_siren():
    samples = []
    n = int(SAMPLE_RATE * 0.8)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 600 + 300 * math.sin(2 * math.pi * 3 * t)
        samples.append(0.6 * math.sin(2 * math.pi * freq * t))
    write_wav("siren.wav", samples)


def generate_whistle():
    s = sweep(800, 2400, 0.4, 0.6, decay=1.0)
    s2 = sweep(2400, 2000, 0.2, 0.4, decay=2.0)
    write_wav("whistle.wav", concat(s, s2))


def generate_drum():
    hit = noise(0.02, 0.9, decay=50.0)
    body = sine(60, 0.3, 0.9, decay=6.0)
    tone = sine(120, 0.15, 0.4, decay=10.0)
    write_wav("drum.wav", mix(hit, body, tone))


def generate_chime():
    bells = []
    freqs = [1047, 1319, 1568, 2093]  # C6, E6, G6, C7
    for j, f in enumerate(freqs):
        offset = [0.0] * int(SAMPLE_RATE * 0.12 * j)
        tone = sine(f, 1.0, 0.5, decay=2.0)
        h = sine(f * 2, 1.0, 0.15, decay=3.0)
        bells.append(offset + mix(tone, h))
    write_wav("chime.wav", mix(*bells))


def generate_swoosh():
    s = sweep(2000, 200, 0.35, 0.5, decay=2.0)
    n = noise(0.35, 0.4, decay=3.5)
    write_wav("swoosh.wav", mix(s, n))


def generate_laugh():
    # Tremolo modulated tone - "ha ha ha"
    samples = []
    n = int(SAMPLE_RATE * 0.6)
    for i in range(n):
        t = i / SAMPLE_RATE
        tremolo = 0.5 + 0.5 * max(0, math.sin(2 * math.pi * 8 * t))
        freq = 250 + 30 * math.sin(2 * math.pi * 2 * t)
        env = 0.7 * math.exp(-1.5 * t)
        samples.append(env * tremolo * math.sin(2 * math.pi * freq * t))
    write_wav("laugh.wav", samples)


if __name__ == "__main__":
    generators = [
        generate_boom, generate_crash, generate_bang, generate_ding,
        generate_ping, generate_alert, generate_warn, generate_error,
        generate_tada, generate_wow, generate_oops, generate_beep,
        generate_buzz, generate_pop, generate_whoosh,
        generate_splash, generate_zap, generate_honk, generate_click,
        generate_siren, generate_whistle, generate_drum, generate_chime,
        generate_swoosh, generate_laugh,
    ]
    for gen in generators:
        name = gen.__name__.replace("generate_", "")
        print(f"Generating {name}...")
        gen()
    print(f"Done! {len(generators)} sounds generated in {SOUNDS_DIR}")
