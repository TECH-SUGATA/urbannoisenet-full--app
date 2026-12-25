"""YAMNet-based classifier: audio goes in, 10 class probabilities come out (one ONNX file).

Trained in Google Colab on UrbanSound8K. Audio is prepared exactly as in training:
16 kHz mono, first 4 seconds, DC offset removed, padded to at least 1 second.
"""
import io
import os

import librosa
import numpy as np
import onnxruntime as ort

FILE = "yamnet_urban.onnx"
SR = 16000
META = {"feature_version": "yamnet", "accuracy_mean": 0.7808, "dataset": "UrbanSound8K",
        "evaluation": "leave-one-official-fold-out (per clip)"}


def load(directory: str) -> ort.InferenceSession:
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = opts.inter_op_num_threads = 1     # small server: keep CPU and memory use low
    opts.enable_cpu_mem_arena = False
    return ort.InferenceSession(os.path.join(directory, FILE), opts, providers=["CPUExecutionProvider"])


def _run(session: ort.InferenceSession, y: np.ndarray) -> np.ndarray:
    if len(y) < SR:
        y = np.pad(y, (0, SR - len(y)))
    return session.run(None, {session.get_inputs()[0].name: y.astype(np.float32)})[0][0]


def predict(session: ort.InferenceSession, data: bytes, names: list[str]) -> tuple[list[dict], list[dict]]:
    """Return the three most likely classes for the clip, and the best class for each 2-second window."""
    y, _ = librosa.load(io.BytesIO(data), sr=SR, mono=True, duration=4)
    y = y - float(np.mean(y))
    p = _run(session, y)
    top = [{"label": names[i], "confidence": round(float(p[i]) * 100, 2)} for i in np.argsort(p)[::-1][:3]]
    timeline = []
    size = 2 * SR
    if len(y) > size:
        starts = list(range(0, len(y) - size + 1, SR))
        if starts[-1] + size < len(y):
            starts.append(len(y) - size)
        for s in starts:
            w = _run(session, y[s:s + size])
            i = int(w.argmax())
            timeline.append({"start": round(s / SR, 1), "end": round((s + size) / SR, 1),
                             "label": names[i], "confidence": round(float(w[i]) * 100, 1)})
    return top, timeline
