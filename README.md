# Qwen4-35B on an 8 GB graphics card

Settings and measurements for running an uncensored Qwen4-35B-A3B at about **90 tokens a second** on an RTX 5060 with 8 GB. The model file is 28 GB, so most of it runs from normal memory.

I didn't make the model or the engine. This repo has the settings I ended up with, every result I measured, and a small speed test.

| | |
|---|---|
| Graphics card | RTX 5060, 8 GB |
| Processor | Ryzen 5 9600X |
| Memory | 32 GB DDR5-6000 |
| System | Windows 11 |
| Engine | [Basalt](https://github.com/jesdga95/basalt) 0.10.0 and 0.11.0 |
| Model file | [Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-abliterated](https://huggingface.co/raghualgt/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-abliterated-Basalt) by raghualgt |

## Which file is best

135 tasks, each run 3 times: 40 reasoning, 25 on following instructions, 70 coding. Coding answers were run against tests. Thinking was off.

| File | Solved, of 405 | Reasoning, of 120 | Instructions, of 75 | Coding, of 210 | Tokens/s, writing text |
|---|---|---|---|---|---|
| **IQ3_XXS (this one)** | **366** | 119 | 73 | 174 | 99, 101 |
| IQ3_S, less compressed | 360 | 118 | 65 | 177 | 94, 101 |
| Other 4-bit file | 360 | 115 | 70 | 175 | 89, 95 |
| 4-bit file I started with | 356 | 117 | 68 | 171 | 96, 102 |
| Uncensored 2.5-bit file | 352 | 112 | 66 | 174 | 98, 94 |
| 2.25-bit file | 341 | 111 | 67 | 163 | 137, 142 |

IQ3_XXS solved the most, but 10 tasks more than the 4-bit file can be chance (p = 0.25). What it clearly did better: it left about 8 GiB of memory free instead of 4, and read long texts about twice as fast.

With thinking on (`"reasoning_effort": "high"`), coding went from 174 to **191 of 210**. It takes a lot longer per answer.

## Settings that made a difference

These come from an earlier test with the 4-bit file and other questions, so compare them only with each other.

| Setting | Tokens/s |
|---|---|
| Start | 40 |
| `kv: nvfp4` | 47 |
| and `drafter: mtp` | 49 |
| and `max-context: 65536` | 53 |

One run each, so a few tokens are noise. The step to `nvfp4` is the one I trust.

## Settings that did nothing

On IQ3_XXS, two runs each: holding back less graphics memory, 8-bit conversation memory, 32K or 128K context, longer guesses (`spec`), more expert swaps (`adapt-swaps`), a longer `mtp-window`. All were within normal variation. They are in `results/speed.csv` so you can skip them.

## Use it

1. Install Basalt with its own [guide](https://github.com/jesdga95/basalt/blob/main/docs/install.md).
2. Download the model file into a folder called `models`. Its SHA-256 is `99aab867907b4c5de44379e5889889e05c422881235f152a55afebac7f2c737e`.
3. Start it from the folder that holds `models` and `config.json`:

```
basalt serve --config config.json
```

It answers on `http://127.0.0.1:8080`, on your own computer only. It loads at the first question and leaves memory after 15 idle minutes. `min-free-vram-mib: 5000` means it only loads when that much graphics memory is free.

I also use an expert profile, a file Basalt learns from your own use. Mine isn't here because it comes from my work, so your speed may differ a little.

Measure yours, no installs needed beyond Python:

```
python bench.py
```

## What to know before you rely on it

- One computer. Other hardware will give other numbers.
- Speeds move about 10% between runs, sometimes more.
- I made the task sets with AI help and they aren't published, so nobody can repeat the scores exactly. Every pass and fail is in `results/quality.csv`.
- Uncensored means the model rarely refuses. What you do with it is up to you.

## Credits

- Model: [Qwen](https://huggingface.co/Qwen/Qwen4-35B-A3B). Compression: [ISTA-DASLab](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF). Uncensored Basalt file: raghualgt. All Apache 2.0.
- Engine: Basalt by Jesús Gulfo, MIT.

The settings, results and `bench.py` in this repo are [MIT](LICENSE).
