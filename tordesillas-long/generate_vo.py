"""Generate crystal-clear 44.1 kHz lossless vo.wav for the 16:9 2.5-min documentary via free Edge TTS."""
import asyncio
import os
import subprocess
import numpy as np
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))

BEATS_TEXT = [
    # Chapter 1: The Question & 1492
    "Brazil speaks Portuguese. Almost every other country in South America speaks Spanish.",
    "The reason starts in 1492, when Christopher Columbus sailed west for Spain.",
    "Portugal had already spent decades exploring Africa's coast, and both kingdoms claimed the new Atlantic routes.",
    "In May 1493, Pope Alexander VI tried to settle it, drawing a line 100 leagues west of Cape Verde.",
    # Chapter 2: The 1494 Line
    "Spain got everything west of that line. Portugal got the east.",
    "Portugal's King John II hated the deal, wanting more ocean room to round Africa.",
    "On June 7, 1494, diplomats met in Tordesillas, Spain, and pushed the line further west.",
    "The new boundary sat 370 leagues west of Cape Verde, roughly 2,100 kilometers into the Atlantic.",
    # Chapter 3: The Surprise & 1500 Landfall
    "Neither kingdom realized that shifted meridian sliced straight through the eastern bulge of South America.",
    "Six years later, on April 22, 1500, Pedro Álvares Cabral reached Porto Seguro and claimed the coast for Portugal.",
    "Early settlements clung to the shore, because everything west of that line legally belonged to Spain.",
    # Chapter 4: The Other Side of the World - Zaragoza 1529
    "Then in 1519, Ferdinand Magellan sailed west from Seville to find a back door to Asia's Spice Islands.",
    "His fleet threaded South America's southern strait in 1520, crossed the Pacific, and reached the Philippines in 1521.",
    "Magellan was killed there, yet one surviving ship, the Victoria, reached the Moluccas and returned to Spain in 1522.",
    "Now Spain and Portugal collided on the opposite side of the globe, both claiming the Moluccas.",
    "On April 22, 1529, they signed the Treaty of Zaragoza, drawing a second line 297.5 leagues east of the islands.",
    "Portugal paid Spain 350,000 gold ducats to keep the Spice Islands.",
    # Chapter 5: Expanding West & The 1750 Treaty of Madrid
    "Back in South America, Portuguese expeditions pushed far west of the 1494 line into the Amazon and interior.",
    "In 1749, diplomat Alexandre de Gusmão brought a detailed map to Madrid to prove settlers already lived there.",
    "Under the 1750 Treaty of Madrid, actual settlement replaced the old meridian.",
    "Portugal gave up a coastal outpost in Uruguay, and Spain recognized Portugal's vast interior.",
    "Spain kept the silver lands of Peru and Mexico. Portugal kept half a continent.",
    "All because two kingdoms drew one line across an ocean they had barely mapped.",
]

VOICE = "en-GB-RyanNeural"
RATE = "+0%"
SR = 44100


async def synth(raw_mp3):
    full_text = "\n\n".join(BEATS_TEXT)
    comm = edge_tts.Communicate(full_text, VOICE, rate=RATE)
    await comm.save(raw_mp3)


def tighten_pauses_clean(raw_mp3, out_wav, target_gap=0.50):
    """Decode cleanly at 44.1 kHz, highpass 80 Hz, tighten long gaps with 20 ms cosine crossfades."""
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", raw_mp3, "-af", "highpass=f=80", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True
    ).stdout
    x = np.frombuffer(pcm, np.float32).copy()
    win = int(0.02 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    silent = rms < 0.006
    min_run = int(0.65 * SR)
    keep_half = int((target_gap / 2) * SR)
    xfade = int(0.020 * SR)

    segments = []
    i = 0
    n = len(x)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            if i == 0:
                segments.append(np.zeros(int(0.06 * SR), np.float32))
            elif j == n:
                segments.append(np.zeros(int(0.08 * SR), np.float32))
            elif (j - i) > min_run:
                segments.append(x[i:i + keep_half])
                segments.append(x[j - keep_half:j])
            else:
                segments.append(x[i:j])
            i = j
        else:
            j = i
            while j < n and not silent[j]:
                j += 1
            segments.append(x[i:j])
            i = j

    y = segments[0].copy()
    for seg in segments[1:]:
        if len(y) > xfade and len(seg) > xfade:
            t = np.linspace(0, 1, xfade, dtype=np.float32)
            w_out = 0.5 * (1 + np.cos(np.pi * t))
            w_in = 1.0 - w_out
            y[-xfade:] = y[-xfade:] * w_out + seg[:xfade] * w_in
            y = np.concatenate([y, seg[xfade:]])
        else:
            y = np.concatenate([y, seg])

    peak = np.abs(y).max() + 1e-9
    y = y * (0.88 / peak)
    import wave
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"Clean VO: {len(x)/SR:.2f}s -> {len(y)/SR:.2f}s -> {out_wav}")


if __name__ == "__main__":
    raw = os.path.join(HERE, "vo_raw.mp3")
    out = os.path.join(HERE, "vo.wav")
    asyncio.run(synth(raw))
    tighten_pauses_clean(raw, out)
    if os.path.exists(raw):
        os.remove(raw)
