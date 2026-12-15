"""Re-score a no-BOS model with a start token prepended so every content token is scored.

Usage: python first_token.py <display-name> <hf-id> <intrinsic-key>
Writes /projects/sandbox/.tools/first_token_<name>.json
"""
import os, sys, json, math, time
import torch, pandas as pd
from transformers import AutoTokenizer, AutoModelForCausalLM
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis"))
import common as C

name, hf, key = sys.argv[1:4]
torch.set_num_threads(8)
tk = AutoTokenizer.from_pretrained(hf)
model = AutoModelForCausalLM.from_pretrained(hf, torch_dtype=torch.float32)
model.eval()
start = tk.bos_token_id if tk.bos_token_id is not None else tk.eos_token_id
corpus = pd.read_csv(os.path.join(C.REPO, "data/raw/intrinsic_evaluation_datasets/diverse_sentences.csv"))
rec, _ = C.load_intrinsic_items(key)
res = {}
t0 = time.time()
for col, pre in (("sinhala_unicode", "unicode"), ("sinhala_romanized", "romanized")):
    orig, full, first = [], [], []
    for text in corpus[col]:
        ids = tk(text, add_special_tokens=False)["input_ids"]
        with torch.no_grad():
            x = torch.tensor([ids])
            lo = model(x).logits.float().log_softmax(-1)[0]
            o = -sum(lo[i - 1, ids[i]].item() for i in range(1, len(ids)))
            x2 = torch.tensor([[start] + ids])
            lo2 = model(x2).logits.float().log_softmax(-1)[0]
            f = -sum(lo2[i, ids[i]].item() for i in range(len(ids)))
            f1 = -lo2[0, ids[0]].item()
        orig.append(o); full.append(f); first.append(f1)
    nb = rec[f"{pre}_nbytes"].sum(); nw = rec[f"{pre}_nwords"].sum()
    res[pre] = {"orig_nll_sum": sum(orig), "recorded_nll_sum": float(rec[f"{pre}_nll"].sum()),
                "full_nll_sum": sum(full), "first_token_nll_sum": sum(first),
                "orig_bpw": sum(orig) / nw / math.log(2), "full_bpw": sum(full) / nw / math.log(2),
                "first_token_bits_per_sentence": sum(first) / len(first) / math.log(2)}
    print(name, pre, {k: round(v, 3) for k, v in res[pre].items()}, f"{time.time()-t0:.0f}s", flush=True)
res["gap_bpw_orig"] = res["romanized"]["orig_bpw"] - res["unicode"]["orig_bpw"]
res["gap_bpw_full"] = res["romanized"]["full_bpw"] - res["unicode"]["full_bpw"]
print(name, "gap orig %.2f full %.2f" % (res["gap_bpw_orig"], res["gap_bpw_full"]))
json.dump(res, open(os.path.join(DATA, f"rescore_{name}.json"), "w"), indent=1)
