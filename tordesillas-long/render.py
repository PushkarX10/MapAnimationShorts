"""Render 1920x1080 frames (4 light workers) and mix crystal-clear VO with CC0 studio foley SFX."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, subprocess, json, wave
import numpy as np
from multiprocessing import Process

sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
SR = 44100
N_WORKERS = 4


def worker(i, a, b):
    import mapscene as scene
    scene.setup()
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", f"{OUT}/seg{i}.mp4"],
        stdin=subprocess.PIPE
    )
    for f in range(a, b):
        p.stdin.write(scene.frame(f).tobytes())
        if f % 200 == 0:
            print(f"w{i} {f}", flush=True)
    p.stdin.close()
    p.wait()


def _load_wav_mono(path):
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True
    ).stdout
    x = np.frombuffer(pcm, np.float32).copy()
    if len(x) > 400:
        fade = min(220, len(x) // 6)
        x[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        x[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    peak = np.abs(x).max()
    if peak > 1e-6:
        x /= peak
    return x


def load_sfx():
    """Load genuine CC0 1.0 WAV foley from sfx/ (zero white-noise static)."""
    sfx_dir = os.path.join(HERE, "sfx")
    S = {}
    for k, fname in [("slap", "slap.wav"), ("type", "type.wav"), ("slide", "slide.wav"), ("marker", "marker.wav")]:
        p = os.path.join(sfx_dir, fname)
        if os.path.exists(p):
            S[k] = _load_wav_mono(p)
    if "marker" in S:
        S["scribble"] = S["marker"] * 0.75
    return S


def mix(events, dur_frames):
    vo_path = os.path.join(HERE, "vo.wav")
    if not os.path.exists(vo_path):
        vo_path = os.path.join(HERE, "vo.mp3")
    vo = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", vo_path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True
    ).stdout
    vo = np.frombuffer(vo, np.float32)
    N = int(dur_frames / 30 * SR) + SR
    bus = np.zeros(N, np.float32)
    off = int(4 / 30 * SR)
    bus[off:off + len(vo)] += vo
    vo_peak = float(np.abs(vo).max())
    S = load_sfx()
    last_any = -99
    last_by_name = {}
    for name, f, vol in sorted(events, key=lambda e: e[1]):
        if name not in S:
            continue
        if f - last_by_name.get(name, -99) < 6:
            continue
        if f - last_any < 3:
            continue
        last_by_name[name] = f
        last_any = f
        s0 = int(f / 30 * SR)
        clip = S[name] * vol * vo_peak * 0.18
        end = min(N, s0 + len(clip))
        if end > s0:
            bus[s0:end] += clip[:end - s0]
    bus = bus[:int(dur_frames / 30 * SR)]
    mx = float(np.abs(bus).max())
    if mx > 0.96:
        bus *= 0.96 / mx
    with wave.open(f"{OUT}/mix.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(bus, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    import mapscene as scene
    scene.setup()
    D = scene.DUR
    if "--audio" not in sys.argv:
        step = (D // N_WORKERS // 2) * 2
        ranges = [(i * step, (i + 1) * step if i < N_WORKERS - 1 else D) for i in range(N_WORKERS)]
        ps = [Process(target=worker, args=(i, a, b)) for i, (a, b) in enumerate(ranges)]
        [p.start() for p in ps]
        [p.join() for p in ps]
        with open(f"{OUT}/list.txt", "w") as lf:
            for i in range(N_WORKERS):
                lf.write(f"file 'seg{i}.mp4'\n")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/video.mp4"],
            check=True
        )
    mix(scene.SFX, D)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/video.mp4", "-i", f"{OUT}/mix.wav",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/map-story.mp4"],
        check=True
    )
    json.dump(scene.SFX, open(f"{OUT}/sfx_events.json", "w"))
    print("done", D, "frames,", len(scene.SFX), "sfx events")
