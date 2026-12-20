"""Export a trained run to ONNX, quantize it to int8, check it still agrees, and copy it to the backend.

Run: .venv/bin/python export_onnx.py runs/xlmr

Produces <run>/onnx/{model.onnx, model.int8.onnx} and copies the int8 model, tokenizer.json and
config.json to backend/models/hamdard-xlmr/ (git-ignored), where the API loads them on start.
One forward pass returns all three heads: sentiment_logits, emotion_logits, crisis_logits.
"""

import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import onnxruntime as ort
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from sklearn.metrics import f1_score
from torch import nn
from transformers import AutoTokenizer

from train_multitask import TASKS, MultiTaskModel, load, predict

ROOT = Path(__file__).resolve().parent
BACKEND_MODEL_DIR = ROOT.parent / "backend" / "models" / "hamdard-xlmr"
CHECK_N = 400  # test examples per task used to compare int8 against the original


class AllHeads(nn.Module):
    """One encoder pass -> logits for every task (the training model runs one task at a time)."""

    def __init__(self, model: MultiTaskModel):
        super().__init__()
        self.model = model

    def forward(self, input_ids, attention_mask):
        cls = self.model.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state[:, 0]
        return tuple(self.model.heads[t](cls) for t in TASKS)


def main():
    run = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "runs/xlmr")
    best, out = run / "best", run / "onnx"
    out.mkdir(exist_ok=True)
    cfg = json.loads((best / "config.json").read_text())
    tok = AutoTokenizer.from_pretrained(best)

    model = MultiTaskModel(cfg["encoder"])
    model.load_state_dict(torch.load(best / "model.pt", map_location="cpu"))
    model.eval()
    wrapper = AllHeads(model).eval()

    sample = tok(["mujhe aaj bohat pareshani ho rahi hai"], return_tensors="pt")
    fp32, int8 = out / "model.onnx", out / "model.int8.onnx"
    print("exporting ...")
    torch.onnx.export(
        wrapper,
        (sample["input_ids"], sample["attention_mask"]),
        str(fp32),
        input_names=["input_ids", "attention_mask"],
        output_names=[f"{t}_logits" for t in TASKS],
        dynamic_axes={"input_ids": {0: "batch", 1: "seq"}, "attention_mask": {0: "batch", 1: "seq"},
                      **{f"{t}_logits": {0: "batch"} for t in TASKS}},
        opset_version=17,
        dynamo=False,
    )
    print("quantizing ...")
    quantize_dynamic(str(fp32), str(int8), weight_type=QuantType.QInt8)
    for f in (fp32, int8):
        print(f"  {f.name}: {f.stat().st_size / 1e6:.0f} MB")

    # Does int8 still give the same answers as the original PyTorch model? Reload it first:
    # torch.onnx.export (legacy tracer) leaves the exported model altered.
    model = MultiTaskModel(cfg["encoder"])
    model.load_state_dict(torch.load(best / "model.pt", map_location="cpu"))
    model.eval()
    session = ort.InferenceSession(str(int8), providers=["CPUExecutionProvider"])
    args = SimpleNamespace(batch_size=16, max_len=cfg["max_len"])
    report = {}
    for i, task in enumerate(TASKS):
        rows = load(task, "test")[:CHECK_N]
        torch_probs, y = predict(model, tok, task, rows, args, torch.device("cpu"))
        onnx_probs = []
        for start in range(0, len(rows), 32):
            enc = tok([r["text"] for r in rows[start:start + 32]], truncation=True, max_length=cfg["max_len"],
                      padding=True, return_tensors="np")
            logits = session.run(None, {"input_ids": enc["input_ids"].astype(np.int64),
                                        "attention_mask": enc["attention_mask"].astype(np.int64)})[i]
            e = np.exp(logits - logits.max(1, keepdims=True))
            onnx_probs.append(e / e.sum(1, keepdims=True))
        onnx_probs = np.concatenate(onnx_probs)
        agree = float((torch_probs.argmax(1) == onnx_probs.argmax(1)).mean())
        f1_t = f1_score(y, torch_probs.argmax(1), average="macro")
        f1_q = f1_score(y, onnx_probs.argmax(1), average="macro")
        report[task] = {"agreement": agree, "macro_f1_fp32": f1_t, "macro_f1_int8": f1_q}
        print(f"  {task:9s} same prediction {agree:.1%}   macro-F1 fp32 {f1_t:.3f} -> int8 {f1_q:.3f}")
    (out / "quantization_check.json").write_text(json.dumps(report, indent=2))

    BACKEND_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(int8, BACKEND_MODEL_DIR / "model.int8.onnx")
    shutil.copy(best / "tokenizer.json", BACKEND_MODEL_DIR / "tokenizer.json")
    (BACKEND_MODEL_DIR / "config.json").write_text(json.dumps(
        {**cfg, "outputs": [f"{t}_logits" for t in TASKS]}, indent=2))
    print(f"copied to {BACKEND_MODEL_DIR}")


if __name__ == "__main__":
    main()
