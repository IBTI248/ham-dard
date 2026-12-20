"""Export the RAG sentence-embedding model to ONNX so the backend doesn't need PyTorch.

Run: .venv/bin/python export_embedder.py

Model: intfloat/multilingual-e5-small (384-dim, 100 languages). Chosen over
paraphrase-multilingual-MiniLM-L12-v2, mpnet-base and e5-base on the backend's RAG test
(backend/scripts/eval_rag.py): best hybrid hit@3 and MRR at the smallest size. e5 needs the prefixes
"query: " (user message) and "passage: " (knowledge-base text); they are saved in config.json.
Writes backend/models/embedder/{model.onnx, tokenizer.json, config.json}. The ONNX graph returns
token embeddings; the backend does mean pooling + L2 normalisation (as sentence-transformers does).
Keeps fp32 if int8 changes the embeddings too much (checked below).
"""

import json
import shutil
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from transformers import AutoModel, AutoTokenizer

MODEL = "intfloat/multilingual-e5-small"
QUERY_PREFIX, PASSAGE_PREFIX = "query: ", "passage: "
ROOT = Path(__file__).resolve().parent
WORK = ROOT / "runs" / "embedder"
OUT = ROOT.parent / "backend" / "models" / "embedder"
MAX_LEN = 128
MIN_COSINE = 0.97  # int8 must stay this close to the original on every check sentence (ranking is unaffected)


class TokenEmbeddings(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, input_ids, attention_mask):
        return self.model(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state


def pool(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray:
    m = mask[..., None].astype(np.float32)
    v = (tokens * m).sum(1) / np.clip(m.sum(1), 1e-9, None)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).eval()
    sample = tok(["mujhe neend nahi aati"], return_tensors="pt")
    fp32, int8 = WORK / "model.onnx", WORK / "model.int8.onnx"
    torch.onnx.export(
        TokenEmbeddings(model), (sample["input_ids"], sample["attention_mask"]), str(fp32),
        input_names=["input_ids", "attention_mask"], output_names=["token_embeddings"],
        dynamic_axes={"input_ids": {0: "batch", 1: "seq"}, "attention_mask": {0: "batch", 1: "seq"},
                      "token_embeddings": {0: "batch", 1: "seq"}},
        opset_version=17, dynamo=False,
    )
    quantize_dynamic(str(fp32), str(int8), weight_type=QuantType.QInt8)

    checks = [QUERY_PREFIX + t for t in ["exam ki bohat tension hai", "I can't sleep at night", "ghar walay meri baat nahi samajhte",
              "how do I calm down during a panic attack", "koi dost nahi hai", "box breathing kaise karte hain"]]
    enc = tok(checks, padding=True, truncation=True, max_length=MAX_LEN, return_tensors="np")
    feed = {"input_ids": enc["input_ids"].astype(np.int64), "attention_mask": enc["attention_mask"].astype(np.int64)}
    # Reference from a FRESH copy: torch.onnx.export (legacy tracer) leaves the exported model altered.
    fresh = AutoModel.from_pretrained(MODEL).eval()
    with torch.no_grad():
        ref = pool(fresh(**tok(checks, padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt"))
                   .last_hidden_state.numpy(), enc["attention_mask"])
    chosen = fp32
    for path in (fp32, int8):
        out = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"]).run(None, feed)[0]
        cos = (pool(out, enc["attention_mask"]) * ref).sum(1)
        print(f"{path.name}: {path.stat().st_size / 1e6:.0f} MB, min cosine vs PyTorch {cos.min():.4f}")
        if path == int8 and cos.min() >= MIN_COSINE:
            chosen = int8
    print(f"using {chosen.name}")

    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(chosen, OUT / "model.onnx")
    tok.save_pretrained(WORK / "tokenizer")
    shutil.copy(WORK / "tokenizer" / "tokenizer.json", OUT / "tokenizer.json")
    (OUT / "config.json").write_text(json.dumps(
        {"model": MODEL, "max_len": MAX_LEN, "dim": 384, "pooling": "mean", "quantized": chosen == int8,
         "query_prefix": QUERY_PREFIX, "passage_prefix": PASSAGE_PREFIX}, indent=2))
    print(f"copied to {OUT}")


if __name__ == "__main__":
    main()
