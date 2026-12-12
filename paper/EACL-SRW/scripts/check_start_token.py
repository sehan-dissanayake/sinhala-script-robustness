"""Check whether each model's recorded run scored every content token.

n_scored in the recorded CSV is seq_len - 1. If the tokenizer prepends a BOS
token, seq_len = content + 1, so n_scored == content tokens and every content
token is predicted. If it does not, n_scored == content - 1 and the first
content token is never scored.
"""
import os, sys, json
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis"))
import common as C
from transformers import AutoTokenizer

IDS = {
 "OPT-350M": "facebook/opt-350m", "Pythia-410M": "EleutherAI/pythia-410m",
 "BLOOM-560M": "bigscience/bloom-560m", "BLOOM-1B1": "bigscience/bloom-1b1",
 "TinyLlama-1.1B-Chat": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
 "Llama-3.2-1B": "unsloth/Llama-3.2-1B", "Cerebras-GPT-1.3B": "cerebras/Cerebras-GPT-1.3B",
 "OPT-1.3B": "facebook/opt-1.3b", "LaMini-GPT-1.5B": "MBZUAI/LaMini-GPT-1.5B",
 "Qwen1.5-1.8B": "Qwen/Qwen1.5-1.8B", "OPT-2.7B": "facebook/opt-2.7b",
 "StableLM-Zephyr-3B": "stabilityai/stablelm-zephyr-3b", "BLOOM-3B": "bigscience/bloom-3b",
 "SmolLM3-3B": "HuggingFaceTB/SmolLM3-3B", "Llama-3.2-3B": "unsloth/Llama-3.2-3B",
 "Qwen3.5-4B-Base": "Qwen/Qwen3.5-4B-Base", "Qwen3.5-4B": "Qwen/Qwen3.5-4B",
 "Mistral-7B-v0.3": "unsloth/mistral-7b-v0.3", "Zephyr-7B-beta": "HuggingFaceH4/zephyr-7b-beta",
 "Qwen2-7B": "Qwen/Qwen2-7B", "Qwen2-7B-Instruct": "Qwen/Qwen2-7B-Instruct",
 "Llama-3.1-8B": "unsloth/Meta-Llama-3.1-8B", "Llama-3.1-8B-Instruct": "unsloth/Llama-3.1-8B-Instruct",
 "Hormoz-8B": "mann-e/Hormoz-8B", "Minitron-8B-Base": "nvidia/Minitron-8B-Base",
 "Gemma-7B": "unsloth/gemma-7b", "Qwen3.5-9B-Base": "Qwen/Qwen3.5-9B-Base",
 "Qwen3.5-9B": "Qwen/Qwen3.5-9B", "Gemma-2-9B": "unsloth/gemma-2-9b",
 "Mistral-Nemo-Base-2407": "unsloth/Mistral-Nemo-Base-2407", "Phi-4-14B": "microsoft/phi-4",
}
corpus = pd.read_csv(os.path.join(C.REPO, "data/raw/intrinsic_evaluation_datasets/diverse_sentences.csv"))
out = {}
for name, (key) in [(v[0], k) for k, v in C.INTRINSIC_MODELS.items()]:
    hf = IDS[name]
    try:
        tk = AutoTokenizer.from_pretrained(hf)
    except Exception as e:
        print(name, "FAILED", hf, str(e)[:120]); continue
    div, _ = C.load_intrinsic_items(key)
    res = {}
    for col, pre in (("sinhala_unicode", "unicode"), ("sinhala_romanized", "romanized")):
        nospec = [len(tk(t, add_special_tokens=False)["input_ids"]) for t in corpus[col]]
        withspec = [len(tk(t)["input_ids"]) for t in corpus[col]]
        rec = div[f"{pre}_nscored"].astype(int).tolist()
        d_nospec = pd.Series(rec) - pd.Series(nospec)
        d_with = pd.Series(rec) - (pd.Series(withspec) - 1)
        res[pre] = {"rec_minus_content": d_nospec.value_counts().to_dict(),
                    "rec_matches_withspec": float((d_with == 0).mean())}
    bos = tk(corpus.sinhala_unicode[0])["input_ids"][0] != tk(corpus.sinhala_unicode[0], add_special_tokens=False)["input_ids"][0]
    out[name] = {"hf": hf, "adds_bos": bool(bos), **res}
    print(f"{name:24s} bos={bos!s:5s} uni {res['unicode']['rec_minus_content']} match={res['unicode']['rec_matches_withspec']:.3f} | rom {res['romanized']['rec_minus_content']} match={res['romanized']['rec_matches_withspec']:.3f}", flush=True)
json.dump(out, open(os.path.join(DATA, "start_token_check.json"), "w"), indent=1, default=str)
