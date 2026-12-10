"""Generate draft voiceover vo.mp3 using free Edge TTS and tighten inter-beat pauses to ~0.42s."""
import asyncio
import os
import subprocess
import numpy as np
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))

BEATS_TEXT = [
    "Brazil speaks Portuguese. Its neighbors speak Spanish.",
    "The story starts in 1492, when Columbus sailed west for Spain.",
    "Spain and Portugal argued over who owned the new lands.",
    "In 1493, the Pope drew a line 100 leagues west of Cape Verde.",
    "Spain got the west. Portugal got the east.",
    "Portugal's king hated it, wanting more Atlantic room.",
    "So in June 1494, in Tordesillas, they moved it.",
    "370 leagues west of Cape Verde.",
    "Neither kingdom knew that line sliced straight through South America.",
    "In 1500, Portuguese ships reached Brazil and claimed the coast.",
    "Settlers later pushed past that line.",
    "And that 1494 line is why Brazil speaks Portuguese.",
]

VOICE = "en-GB-RyanNeural"
RATE = "+6%"
SR = 24000


async def synth(raw_mp3):
    full_text = "\n\n".join(BEATS_TEXT)
    comm = edge_tts.Communicate(full_text, VOICE, rate=RATE)
    await comm.save(raw_mp3)


def tighten_pauses(raw_mp3, out_mp3, target_gap=0.42):
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", raw_mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True
    ).stdout
    x = np.frombuffer(pcm, np.float32).copy()
    win = int(0.02 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    silent = rms < 0.008
    # Find contiguous silent runs > 0.55s and trim middle to target_gap
    min_run = int(0.55 * SR)
    keep_half = int((target_gap / 2) * SR)
    out = []
    i = 0
    n = len(x)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            if i == 0:
                out.append(x[max(0, j - int(0.06 * SR)):j])
            elif j == n:
                out.append(x[i:min(n, i + int(0.08 * SR))])
            elif (j - i) > min_run:
                out.append(x[i:i + keep_half])
                out.append(x[j - keep_half:j])
            else:
                out.append(x[i:j])
            i = j
        else:
            j = i
            while j < n and not silent[j]:
                j += 1
            out.append(x[i:j])
            i = j
    y = np.concatenate(out)
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-",
         "-c:a", "libmp3lame", "-b:a", "128k", out_mp3],
        stdin=subprocess.PIPE
    )
    p.stdin.write(y.astype(np.float32).tobytes())
    p.stdin.close()
    p.wait()
    print(f"Tightened {len(x)/SR:.2f}s -> {len(y)/SR:.2f}s -> {out_mp3}")


if __name__ == "__main__":
    raw = os.path.join(HERE, "vo_raw.mp3")
    out = os.path.join(HERE, "vo.mp3")
    asyncio.run(synth(raw))
    tighten_pauses(raw, out)
