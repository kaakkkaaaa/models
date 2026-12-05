# Running the LLM steps on a Colab GPU

The LLM scripts ([`llm_ner.py`](../scripts/llm_ner.py), [`llm_place.py`](../scripts/llm_place.py)) send requests to an Ollama server, at `OLLAMA_HOST` (default: the local Ollama, `127.0.0.1:11434`). This folder runs that server on a Google Colab GPU instead. The scripts still run on your Mac and reach the GPU through an SSH tunnel. The tunnel uses the [Google Colab CLI](https://developers.googleblog.com/en/introducing-the-google-colab-cli/), which the Pixi environment installs. The pipeline itself stays in uv.

```bash
pixi install                      # once: Python 3.12 + google-colab-cli
pixi run colab-up                 # T4 + qwen3:8b; or: pixi run colab-up T4 qwen3:14b
pixi run colab-tunnel             # leave running; Colab's Ollama is now 127.0.0.1:11435
```

In a second terminal:

```bash
pixi run colab-check              # server version and loaded models, through the tunnel
export OLLAMA_HOST=127.0.0.1:11435
uv run weasel run llm-classify-nerp      # or any scripts/llm_*.py command
OLLAMA_HOST=127.0.0.1:11435 ollama ps    # the Mac's ollama CLI also talks to Colab
```

When you're done:

```bash
pixi run colab-down               # stop the machine; a running one keeps using quota
```

| Task | What it does |
|---|---|
| `colab-up [gpu] [model]` | Creates the Colab session `ollama`. Uploads [`setup_ollama.sh`](setup_ollama.sh), which installs Ollama, starts it with `OLLAMA_NUM_PARALLEL=4`, pulls the model and shows `ollama ps` and `nvidia-smi`. |
| `colab-tunnel` | `ssh -L 11435:127.0.0.1:11434` through `colab ssh --proxy-mode`. Port 11435 keeps the Mac's own Ollama on 11434 usable. |
| `colab-check` | `curl` the remote server through the tunnel. |
| `colab-log` | Last lines of the server log, plus `nvidia-smi`. |
| `colab-status` | Running sessions and compute units left. |
| `colab-down` | Stop the session. |

## Things to know

- **Signing in.** The first `colab` command asks you to sign in to Google; tick every permission on the consent screen. It keeps the token in the macOS keychain. If macOS asks whether `python` may use the keychain, choose *Always Allow*. Otherwise the CLI asks you to sign in again every time.
- **Re-running `colab-up`.** If the server died or you want another model, run `colab ssh -s ollama -- bash /content/setup_ollama.sh MODEL`. Running `colab-up` again would try to create a second session with the same name.
- **Speed.** A single request on a T4 runs at about the same speed as on an M3 Pro. The scripts send one request at a time, so a T4 only helps with a larger model (`qwen3:14b`, ~9 GB, fits in the T4's 16 GB) or after making the scripts send parallel requests.
- **Reproducibility.** With the same model digest and temperature 0, CUDA can still give a few different answers from Apple's GPU. The published model's labels are committed in [`mappings/llm/nerp-classified-qwen3-8b.jsonl`](../mappings/llm/nerp-classified-qwen3-8b.jsonl). Write a Colab run to a new file and check `ollama list` for the digest.
- **Data.** Only span text and sentences from training files go to the VM, never frozen test sets (see the scripts' docstrings). Free Colab machines stop after about 90 minutes idle and 12 hours at most. The scripts write one line per result and resume from where they stopped.

## tok2vec pretraining on a Colab GPU

The same CLI runs `spacy pretrain` on a Colab GPU (session `pretrain`); see [docs/08](../docs/08-pretraining.md).

```bash
pixi run pretrain-up                  # T4 (paid GPUs: pixi run pretrain-up L4)
pixi run pretrain-upload              # config, tokenizer, lexicon, setup script, Wikipedia text
pixi run pretrain-start 2             # passes; runs in the background on the VM
pixi run pretrain-watch               # copy checkpoints to training/pretrain/colab every 5 min (keep running)
pixi run pretrain-log                 # progress and GPU use
pixi run pretrain-down                # stop the VM once the weights are downloaded
```

`colab/setup_pretrain.sh EPOCHS TEXT OUT [RESUME_BIN]` runs on the VM; other texts go to `/content/pretrain/TEXT.jsonl.gz` with `colab ssh -s pretrain -- "cat > FILE" < FILE`.

- **Keep the Mac awake.** Free Colab reclaims a runtime soon after its client disconnects, and an idle-sleeping Mac disconnects. `pretrain-watch` runs under `caffeinate -is`; the lid must stay open, or the Mac must be on power with an external display.
- **Expect cut-offs anyway on the free tier,** and a 503 after a few GPU hours a day. To resume, upload the last checkpoint as `resume/model0.bin` (spaCy then starts at the next pass), and give it only the unread part of the shuffled text, so no text is read twice.
- **Speed:** the T4 is CPU-bound by the Python tokenizer (~30k words/s, GPU ~35% busy). An Apple-silicon Mac with `thinc-apple-ops` is as fast; see `weasel run pretrain`.
- **Large files:** `colab upload` fails with HTTP 500 on files of a few hundred MB, so the text goes over `colab ssh`.
