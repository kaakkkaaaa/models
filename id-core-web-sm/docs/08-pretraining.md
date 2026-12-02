# 08 · tok2vec pretraining

`spacy pretrain` trains the shared tok2vec layer on raw, unlabelled text before the normal training. The UD and NER models then start from those weights instead of random ones. The labelled data is small: 245k words for UD and 276k for NER. Raw text is plentiful. The model stays `sm`-sized, and no vectors are shipped.

All scores are on the frozen test sets, as the mean ± standard deviation over 3 seeds ([`metrics/seeds/summary-pretrain.md`](../metrics/seeds/summary-pretrain.md)). The noise levels in [07](07-noise-and-rule-fix.md#1-run-to-run-noise) apply: about 0.5 for UPOS/LAS, 3–4 for sentence F and about 2 for NER F.

**Chosen: variant B (Wikipedia + truecased Indo4B, 1 pass).** Average LAS is +0.91 and average UPOS +0.34; GSD sentence F is +2.4; NER F is up to +1.7. Wikipedia alone does as well on average, and the user chose B.

## 1. Raw text

| Text | Source | Size | Licence |
|---|---|---|---|
| Indonesian Wikipedia | `wikimedia/wikipedia` `20231101.id`, pinned | 105M words after filtering | CC BY-SA 3.0 / GFDL |
| Indo4B sample | IndoNLU's Indo4B archive (6.0 GB), sampled and truecased | 99M words | SEACrowd states CC0; contents are third-party text |

[`scripts/prepare_pretrain.py`](../scripts/prepare_pretrain.py) (`weasel run prepare-pretrain`) builds both. One filter is shared with the training data: **any paragraph containing a frozen test sentence is removed.** For Wikipedia, that dropped 2,554 paragraphs.

**Wikipedia.** Filtering keeps one paragraph per line.
- **Kept:** prose of at least 12 words that ends in sentence punctuation and is ≥ 70% letters.
- **Dropped:** exact duplicates (151k), and bot stubs beyond 20 per template (70k, for example "X adalah spesies spons yang tergolong dalam kelas Y").

**Indo4B.** Four problems turned up:
- **Dead loader.** The `SEACrowd/indo4b` loader points to a Google Cloud file that returns "Access denied". The same archive is on IndoNLU's Google Drive, now an extra asset in `project.yml` with its MD5.
- **Lowercased.** The archive is fully lowercased: 0 of 20,000 sampled lines contain a capital. Pretraining on it would leave the case features (`SHAPE`, `PREFIX`) untrained, and NER depends on them most.
- **Mostly web crawl.** About two thirds is OSCAR (16 GB of 23 GB); the rest is CoNLL web text, subtitles, Wikipedia and a little news.
- **Licence unclear.** The CC0 label is SEACrowd's. The text itself is third-party, and JW300 was withdrawn from distribution over copyright.

So the Indo4B sample:
- skips its two Wikipedia files (we have them cased) and JW300;
- samples runs of 10 consecutive lines from each remaining source: 47.9M words of OSCAR, 22.7M CoNLL web text, 17.7M subtitles, 9.6M news (Tempo, Kompas) and 1.0M of small sets;
- is **truecased** with a casing table counted on the cased Wikipedia text (808,953 words). On 20,000 held-out Wikipedia paragraphs, the table gets 93.8% of words exactly right. For capitalised words, recall is 84.6% and precision 92.3%. Typical errors: common words that Wikipedia mostly writes inside names (`taman` → `Taman`).

Variant B's text is both files, concatenated and shuffled with seed 0 (`prepare_pretrain.py mix`): 2,931,137 paragraphs, about 204M words.

## 2. Setup

- **Objective:** spaCy's default `PretrainCharacters`, which predicts each word's first and last 4 characters from its context ([`configs/pretrain.cfg`](../configs/pretrain.cfg)). The tok2vec architecture is identical in the UD and NER configs, so one weight file starts both.
- **Fine-tuning:** UD and NER train exactly as before, with `--paths.init_tok2vec` pointing to the weights.

**A config bug to know about.** spaCy only loads `init_tok2vec` when the config's `[pretraining]` section is filled in. Our training configs had an empty section, so the first runs silently ignored the weights: they came out identical to the baseline, loss for loss. Both configs now carry the full section. That changes nothing when no weights are given (step-200 loss identical to the baseline). [`seed_runs.py`](../scripts/seed_runs.py) refuses `--init-tok2vec` if the section is empty.

## 3. Results

Change against the current recipe (`pipe-fixed`, the 0.2.0 recipe with the rule fix). "Wikipedia ×1" and "×2" are 1 and 2 passes; B is 1 pass over Wikipedia + Indo4B, about the same compute as 2 Wikipedia passes.

| | Wikipedia ×1 | Wikipedia ×2 | **B: Wikipedia + Indo4B** |
|---|---:|---:|---:|
| GSD UPOS | +0.43 | +0.50 | **+0.64** |
| GSD LAS | +1.56 | +0.97 | **+1.28** |
| GSD sentence F | +0.5 | +0.8 | **+2.4** |
| CSUI LAS | −1.12 | +0.46 | +0.15 |
| CSUI lemma | −0.59 | +0.14 | −0.31 |
| PUD UPOS | +0.29 | +0.25 | +0.30 |
| PUD LAS | +1.13 | +1.17 | **+1.30** |
| **Average LAS** | +0.52 | +0.87 | **+0.91** |
| **Average UPOS** | +0.27 | +0.25 | **+0.34** |
| NER: NERGRIT | +0.63 | +1.06 | +1.30 |
| NER: NER UI | −0.07 | −0.56 | −1.21 |
| NER: NER UGM | −0.80 | −0.05 | +0.80 |
| NER: Luthfi (Wikipedia gold) | +1.77 | +3.10 | +1.71 |
| NER: NERP (truecased) | +1.93 | +1.00 | +1.43 |
| Silver dev, overall (a guide only) | +0.34 | +0.33 | +0.53 |

Absolute 3-seed means for B:

| Test set | Score |
|---|---|
| GSD | UPOS 93.17, LAS 75.42, sentence F 88.40 |
| CSUI | LAS 68.96 |
| PUD | LAS 66.32 |
| NER | NERGRIT 65.38, NER UI 83.18, NER UGM 76.55, Luthfi 69.33, NERP 73.63 |

What this shows:
- **Pretraining helps on GSD and PUD, under every variant:** about +1.1 to +1.6 LAS and +0.3 to +0.6 UPOS, all beyond the noise.
- **Wikipedia alone, 1 pass, hurt CSUI** (LAS −1.1, lemma −0.6). CSUI is news text, and Wikipedia has almost none. A second pass, or adding Indo4B's news and web text, removes the loss.
- **B against Wikipedia ×2, at equal compute:**
  - B is better on GSD sentence segmentation (88.4 ± 0.4 vs 86.8 ± 0.3) and NER UGM (+0.85);
  - B is worse on the Wikipedia-text NER test (Luthfi, −1.4; B has half as much Wikipedia) and NER UI (−0.65);
  - the rest is within noise, so B adds variety, not a net gain.
- **The gain is modest:** the average LAS gain of about +0.9 is at the low end of the +1–3 expected.

## 4. Compute, and what went wrong

| Run | Where | Notes |
|---|---|---|
| Wikipedia pass 1 | Mac (M3 Pro, `thinc-apple-ops`) | about 25–34k words/s; ~90 min including a sleep |
| Wikipedia pass 2 | Colab T4, free | Cut at 77% of the pass; resumed on lines 1,469,656+ of `wikipedia-id.jsonl` |
| B (1 pass) | Colab T4, free, then paid | Cut at about 25%; resumed on lines 644,850+ of `wiki-indo4b.jsonl`; about 2.5 compute units |

- **Mac vs T4:** with `thinc-apple-ops`, the Mac runs pretraining as fast as a Colab T4 (~30k words/s). The T4 is limited by our pure-Python tokenizer on Colab's single busy CPU core; the GPU sat at ~35%. `thinc-apple-ops` is used only for pretraining, via `uv run --with`, so fine-tuning keeps the standard backend and stays comparable with the baseline.
- **Mac sleep killed free Colab sessions.** Every cut-off followed an idle sleep of the Mac (03:56, 08:24, 10:24 by `pmset -g log`): the client disconnects, and free Colab reclaims the runtime. Checkpoints are now copied to the Mac every 5 minutes (`pixi run pretrain-watch`), under `caffeinate -is`.
- **Free-tier limits:** after about 5 hours of T4 time, free Colab refused new GPUs (HTTP 503).
- **Resuming without repeating text:** spaCy restarts a pass from the beginning, so each resume ran on the unread remainder of the shuffled text. The slices start a little early, so nothing is skipped; a few million tokens are seen twice. The final weights are therefore not exactly reproducible by `weasel run pretrain`, which reads the text once, uninterrupted. They are backed up in the private data repository.
- **Upload size:** `colab upload` fails with HTTP 500 on files of a few hundred MB, so large files go over `colab ssh` (`cat > file`).

## Release

**0.3.0** is the seed-0 UD and NER models trained from B's weights, assembled as before (`weasel run assemble-0.3.0`, `package`, `push-hf`). Its scores match the seed-0 run of `pipe-wikib` exactly ([`metrics/v0.3.0/`](../metrics/v0.3.0/)). The 0.2.0 wheel stays in the Hub repo, so its install link keeps working. The pretrained weights are backed up in the private data repository (`pretrain/weights/`).

## Follow-up: a second pass, and the `PretrainVectors` objective (not adopted)

Both runs continue from B's weights (`wiki-indo4b-pass1.bin`) for one more pass over B's shuffled text:

- **Second pass:** the same objective (`configs/pretrain.cfg`) → `wiki-indo4b-pass2.bin`.
- **Vectors:** `PretrainVectors` ([`configs/pretrain-vectors.cfg`](../configs/pretrain-vectors.cfg)). The tok2vec learns to predict each word's fastText vector (cosine loss), using the pruned `cc.id.300` vectors of id-core-web-md (`id-cc300-p20k`). The vectors are only targets, so the tok2vec has no static vectors and the sm model would still ship without them → `wiki-indo4b-vectors.bin`.

`weasel run seeds-pretrain2` trains the 0.6.x recipe from each (UD `ud-lem` + NER `ner18c-allf`, v0.1 rules, as `pipe-callf`). Only the starting weights change. Mean of 3 seeds ([`metrics/seeds/summary-pretrain2.md`](../metrics/seeds/summary-pretrain2.md)):

| | Pass 1 (current) | + second pass | + vectors pass |
|---|---:|---:|---:|
| GSD LAS / sentence F | 75.56 / 88.00 | 75.92 / 86.02 | 75.34 / 87.56 |
| CSUI LAS / sentence F | 69.72 / 84.89 | 69.88 / 84.66 | **70.89 / 86.27** |
| PUD LAS / sentence F | 67.06 / 90.23 | 66.87 / 89.15 | 67.08 / 90.71 |
| NER: NERGRIT | 67.43 | 66.14 | 65.64 |
| NER: NER UI | 84.64 | 84.46 | 83.99 |
| NER: NER UGM | 77.12 | 75.56 | 76.45 |
| NER: Luthfi (Wikipedia gold) | 72.34 | 72.85 | 73.83 |
| NER: NERP (truecased) | 73.00 | 72.56 | 72.45 |
| NER-18 test (Claude-annotated) | 75.89 | 75.81 | **76.95** |
| NER-18 dev (Claude-annotated) | 72.75 | 72.54 | **74.14** |

- **Second pass: no gain.** LAS moves by −0.2 to +0.4, and sentence F drops on GSD (−2.0, with a seed spread of ±1.7) and PUD (−1.1). NER is flat or slightly down. As with Wikipedia ×2, more of the same objective adds little.
- **Vectors: mixed.** CSUI (news) gains +1.2 LAS and +1.4 sentence F, and both Claude-annotated NER sets gain (+1.1 test, +1.4 dev). But the human-annotated NER tests mostly drop (NERGRIT −1.8, NER UI −0.7, UGM −0.7), and GSD LAS is −0.2. Every NER change is under the ~2 F points a 3-seed comparison can resolve.
- Neither is adopted; the release keeps pass 1.

**UD only, 5 seeds (not adopted either).** To check the CSUI gain, `weasel run seeds-pretrain-ud` trains UD from the vectors weights and keeps NER on pass 1 (`pipe-callf-pvud`), against the current recipe, with seeds 0-4 for both ([`metrics/seeds/summary-pretrain-ud.md`](../metrics/seeds/summary-pretrain-ud.md)):

| | Pass 1 (current) | UD from vectors pass | Change (5 seeds) | Change (3 seeds, above) |
|---|---:|---:|---:|---:|
| CSUI LAS | 69.78 ± 0.62 | 70.38 ± 1.10 | +0.6 | +1.2 |
| CSUI UAS | 79.71 ± 0.54 | 80.17 ± 0.53 | +0.5 | +0.8 |
| CSUI sentence F | 84.99 ± 1.39 | 86.12 ± 0.94 | +1.1 | +1.4 |
| GSD LAS | 75.57 ± 0.11 | 75.66 ± 0.67 | +0.1 | −0.2 |
| PUD LAS | 67.09 ± 0.49 | 67.00 ± 0.31 | −0.1 | 0.0 |

With two more seeds the CSUI LAS gain halves, to about one standard error of the difference; sentence F (+1.1) is about 1.5. GSD and PUD are unchanged, and NER is identical by design. Too small and uncertain for a release, so the vectors weights are not used.

Compute: the runs were cut on Colab overnight (the Mac slept), resumed briefly on the Mac, then finished on Colab (second pass on a T4; a second T4 was refused, so the vectors run used an L4): about 5 compute units in all. Each resume again ran on the unread rest of the text; with checkpoints every 2,000 batches (~5.9M words), the resume point was taken from the log at the last multiple of 2,000 batches, and the slices start 0.5–1M words early. The weights are in `training/pretrain/` (not yet backed up).
