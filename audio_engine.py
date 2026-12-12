"""Run loopback in its own process so even a blocked driver can be restarted."""
import multiprocessing as mp
import time
import traceback
import numpy as np

N = 96
SIZE = 2048
RATE = 48000
WINDOW = np.hanning(SIZE).astype(np.float32)[:, None]
FREQS = np.fft.rfftfreq(SIZE, 1 / RATE)
EDGES = np.geomspace(45, 16000, N + 1)
STARTS = np.searchsorted(FREQS, EDGES)
# Combine adjacent logarithmic bands below the FFT's physical resolution.
BANDS, INDEX = np.unique(STARTS[:-1], return_inverse=True)
ZERO = np.zeros(N, dtype=np.float32)

def spectrum(block):
    a = np.asarray(block, dtype=np.float32).reshape(SIZE, -1)
    if not np.isfinite(a).all():
        a = np.where(np.isfinite(a), a, 0)
    if np.max(np.abs(a)) < 0.0001:
        return ZERO
    # Keep opposite-phase stereo signals from cancelling.
    mag = np.abs(np.fft.rfft(a * WINDOW, axis=0)).max(axis=1) / (SIZE / 2)
    return np.maximum.reduceat(mag[:STARTS[-1]], BANDS)[INDEX]

def record(pipe, enabled, done):
    import soundcard as sc
    while not done.is_set():
        if not enabled.wait(.25):
            continue
        try:
            device = sc.default_speaker().id
            mic = sc.get_microphone(id=device, include_loopback=True)
            if not mic.isloopback or mic.id != device:
                raise RuntimeError('No matching output loopback')
            with mic.recorder(samplerate=RATE, blocksize=SIZE) as rec:
                check = time.monotonic() + 2
                while enabled.is_set() and not done.is_set():
                    values = spectrum(rec.record(numframes=SIZE))
                    now = time.monotonic()
                    pipe.send((now, values, None))
                    if now >= check:
                        if sc.default_speaker().id != device:
                            break
                        check = now + 2
        except (BrokenPipeError, EOFError):
            return
        except Exception:
            pipe.send((time.monotonic(), ZERO, traceback.format_exc()))
            done.wait(2)

class Capture:
    def __init__(self, log):
        self.log = log
        self.worker = None
        self.retry = 0
        self.reset()

    def reset(self):
        self.values = ZERO
        self.last_sound = self.last_frame = float('-inf')

    def start(self):
        self.reader, writer = mp.Pipe(duplex=False)
        self.enabled, self.done = mp.Event(), mp.Event()
        self.enabled.set()
        worker = mp.Process(target=record, args=(writer, self.enabled, self.done), daemon=True)
        try:
            worker.start()
        except Exception:
            self.reader.close()
            raise
        finally:
            writer.close()
        self.worker = worker
        self.deadline = time.monotonic() + 12

    def poll(self, active):
        now = time.monotonic()
        if self.worker is None:
            if active and now >= self.retry:
                self.retry = now + 5
                self.start()
            return
        if not self.worker.is_alive():
            self.log('Audio worker exited. Retrying.')
            self.close()
            return
        if not active and self.enabled.is_set():
            self.enabled.clear()
            self.reset()
        if active and not self.enabled.is_set():
            self.enabled.set()
            self.deadline = now + 5
        try:
            for _ in range(64):
                if not self.reader.poll():
                    break
                stamp, values, error = self.reader.recv()
                if error:
                    self.log(error)
                if active:
                    self.deadline = stamp + 5
                    self.last_frame, self.values = stamp, values
                    if values.max() > 0.00002:
                        self.last_sound = stamp
        except (EOFError, OSError):
            self.close()
            return
        if active and now > self.deadline:
            self.log('Audio capture stalled. Reopening output.')
            self.close()
        if now - self.last_frame > .5:
            self.values = ZERO

    def close(self):
        if self.worker is not None:
            self.done.set()
            self.reader.close()
            self.worker.join(.35)
            if self.worker.is_alive():
                self.worker.terminate()
                self.worker.join(1)
            self.worker.close()
            self.worker = None
            self.retry = time.monotonic() + 2
        self.reset()

