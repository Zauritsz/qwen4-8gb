"""Measures how fast a local model writes and reads, through any OpenAI-compatible server.

    python bench.py                         http://127.0.0.1:8080, model "qwen4"
    python bench.py --url http://127.0.0.1:1234 --model my-model

Needs Python 3.9 or newer and nothing else. Run it twice: speeds move a few percent between runs.
"""
import argparse, json, time, urllib.request

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://127.0.0.1:8080")
p.add_argument("--model", default="qwen4")
a = p.parse_args()

WORDS = "river copper lantern orbit meadow signal harbor velvet engine cactus".split()
LONG = " ".join(WORDS[(i * 7 + i // 9) % 10] + str(i * 37 % 100) for i in range(1500))
TESTS = {
    "text": ("Write a detailed essay on how tides work.", 450),
    "code": ("Write a complete Python LRU cache with TTL, thread safety and unit tests.", 600),
    "planning": ("Plan step by step how to schedule jobs 3,5,7,2,8,4,6 on 3 machines to minimise makespan.", 450),
    "after a long text": (LONG + "\nWhich word comes first? Answer in one sentence.", 60),
}


def ask(prompt, limit):
    # The time in front makes every prompt new, so nothing is answered from a cache.
    body = {"model": a.model, "stream": True, "stream_options": {"include_usage": True}, "max_tokens": limit,
            "messages": [{"role": "user", "content": f"{time.time()} {prompt}"}]}
    req = urllib.request.Request(a.url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start, first, usage = time.time(), None, {}
    with urllib.request.urlopen(req, timeout=600) as r:
        for line in r:
            if not line.startswith(b"data: ") or b"[DONE]" in line:
                continue
            part = json.loads(line[6:])
            usage = part.get("usage") or usage
            delta = (part.get("choices") or [{}])[0].get("delta") or {}
            if first is None and (delta.get("content") or delta.get("reasoning_content")):
                first = time.time()
    end = time.time()
    if first is None:
        raise SystemExit("The model sent no text. Is the model name right?")
    n = usage.get("completion_tokens", 0)
    return first - start, (n - 1) / max(end - first, 1e-6), usage.get("prompt_tokens", 0), n


ask("Say ready.", 8)  # loads the model first, so loading is not counted
print(f"{'test':<20}{'tokens/s':>10}{'first word':>12}{'read':>8}{'wrote':>8}")
for name, (prompt, limit) in TESTS.items():
    wait, speed, read, wrote = ask(prompt, limit)
    print(f"{name:<20}{speed:>10.1f}{wait:>10.1f} s{read:>8}{wrote:>8}")
