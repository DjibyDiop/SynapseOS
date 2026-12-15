"""
SynapseOS 100% Offline Audio Feedback & Read-Aloud Helper
=========================================================
Zero-dependency, non-blocking audio chimes and offline Text-To-Speech (TTS):
  - Sound chimes:
      * Windows: stdlib `winsound.Beep` in a daemon thread
      * Linux/Potato: `paplay` / `aplay` / terminal bell fallback
  - Read-Aloud TTS:
      * Linux (SynapseOS Live ISO): `espeak-ng` (pre-installed offline TTS)
      * Windows: silent/optional PowerShell SAPI or no-op if disabled

Never blocks the GTK UI thread or headless unit tests!
"""

import io
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import wave
from typing import Sequence


def play_chime(kind: str = "correct", enabled: bool = True) -> None:
    """
    Play a short, pleasant non-blocking chime:
      kind = 'correct' | 'wrong' | 'combo' | 'level_up'
    """
    if not enabled or os.environ.get("SYNAPSE_HEADLESS_TEST") == "1":
        return

    def _worker():
        try:
            if sys.platform.startswith("win"):
                import winsound
                if kind == "correct":
                    winsound.Beep(660, 80)
                    winsound.Beep(880, 110)
                elif kind == "combo":
                    winsound.Beep(784, 70)
                    winsound.Beep(988, 70)
                    winsound.Beep(1175, 130)
                elif kind == "level_up":
                    for freq in (523, 659, 784, 1046):
                        winsound.Beep(freq, 80)
                else:  # wrong
                    winsound.Beep(280, 150)
            else:
                # Linux / POSIX lightweight fallback
                if shutil.which("speaker-test"):
                    pass  # avoid hanging speaker-test
                sys.stdout.write("\a")
                sys.stdout.flush()
        except Exception:
            pass

    t = threading.Thread(target=_worker, daemon=True)
    t.start()


def build_pcm_wav_bytes(samples: Sequence[float], sample_rate: int = 11025) -> bytes:
    """
    Encode normalized float samples (typically in [-2.0, 2.0]) into 16-bit mono WAV bytes
    using Python stdlib (`wave` + `struct`) with zero external dependencies.
    """
    if not samples:
        return b""
    peak = max(abs(float(s)) for s in samples)
    # Only attenuate if signal exceeds [-1, 1] so destructive interference (~0) stays silent!
    norm = (1.0 / peak) if peak > 1.0 else 1.0
    int_samples = [
        max(-32767, min(32767, int(round(float(s) * norm * 28000.0))))
        for s in samples
    ]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(struct.pack("<" + "h" * len(int_samples), *int_samples))
    return buf.getvalue()


def play_wav_bytes(wav_bytes: bytes, enabled: bool = True) -> bool:
    """
    Play synthesized 16-bit WAV audio asynchronously in a daemon thread.
    Safe no-op in headless tests or when sound is disabled.
    """
    if not enabled or not wav_bytes or os.environ.get("SYNAPSE_HEADLESS_TEST") == "1":
        return False

    def _worker():
        tmp_path = None
        try:
            fd, tmp_path = tempfile.mkstemp(prefix="synapse_wave_", suffix=".wav")
            os.close(fd)
            with open(tmp_path, "wb") as f:
                f.write(wav_bytes)
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(tmp_path, winsound.SND_FILENAME)
            elif shutil.which("aplay"):
                subprocess.run(["aplay", "-q", tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            elif shutil.which("paplay"):
                subprocess.run(["paplay", tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        except Exception:
            pass
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    threading.Thread(target=_worker, daemon=True).start()
    return True


def speak_text(text: str, lang: str = "en", enabled: bool = True) -> None:
    """
    Speak text aloud completely offline using `espeak-ng` on Linux (or SAPI on Windows if enabled).
    Runs in a background daemon thread so it never blocks UI.
    """
    if not enabled or not text or os.environ.get("SYNAPSE_HEADLESS_TEST") == "1":
        return

    clean_text = text.strip()[:400]

    def _worker():
        try:
            if shutil.which("espeak-ng"):
                voice = "fr" if lang == "fr" else "en"
                subprocess.run(
                    ["espeak-ng", "-v", voice, "-s", "155", clean_text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=8,
                )
            elif shutil.which("espeak"):
                voice = "fr" if lang == "fr" else "en"
                subprocess.run(
                    ["espeak", "-v", voice, "-s", "155", clean_text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=8,
                )
        except Exception:
            pass

    t = threading.Thread(target=_worker, daemon=True)
    t.start()


def build_pcm_wav_bytes(samples: Sequence[float], sample_rate: int = 11025) -> bytes:
    """
    Encode normalized float samples (typically in [-2.0, 2.0]) into 16-bit mono WAV bytes
    using Python stdlib (`wave` + `struct`) with zero external dependencies.
    """
    if not samples:
        return b""
    peak = max(abs(float(s)) for s in samples)
    # Only attenuate if signal exceeds [-1, 1] so destructive interference (~0) stays silent!
    norm = (1.0 / peak) if peak > 1.0 else 1.0
    int_samples = [
        max(-32767, min(32767, int(round(float(s) * norm * 28000.0))))
        for s in samples
    ]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(struct.pack("<" + "h" * len(int_samples), *int_samples))
    return buf.getvalue()


def play_wav_bytes(wav_bytes: bytes, enabled: bool = True) -> bool:
    """
    Play synthesized 16-bit WAV audio asynchronously in a daemon thread.
    Safe no-op in headless tests or when sound is disabled.
    """
    if not enabled or not wav_bytes or os.environ.get("SYNAPSE_HEADLESS_TEST") == "1":
        return False

    def _worker():
        tmp_path = None
        try:
            fd, tmp_path = tempfile.mkstemp(prefix="synapse_wave_", suffix=".wav")
            os.close(fd)
            with open(tmp_path, "wb") as f:
                f.write(wav_bytes)
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(tmp_path, winsound.SND_FILENAME)
            elif shutil.which("aplay"):
                subprocess.run(["aplay", "-q", tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            elif shutil.which("paplay"):
                subprocess.run(["paplay", tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        except Exception:
            pass
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    threading.Thread(target=_worker, daemon=True).start()
    return True
