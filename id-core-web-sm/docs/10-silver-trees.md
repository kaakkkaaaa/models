# 10 · Silver trees and a standalone sentence splitter (not adopted)

Phase 2 found that silver dependency trees gave the largest LAS gain (+2.8 on average) but cost 3.6 sentence F ([06](06-phase-2.md#23-silver-trees-not-adopted)). The idea tested here: let a separately trained sentence splitter set the boundaries, so that the silver trees' bias can't harm segmentation. The silver documents are one sentence each.

**Result: neither the silver trees nor the standalone `senter` improves on 0.4.0.** Both are left out. All scores are on the frozen test sets, as the mean ± standard deviation over 3 seeds ([`metrics/seeds/summary-silver.md`](../metrics/seeds/summary-silver.md)).

## Setup

| Data | Documents | Sentences per document | Sentence-boundary labels |
|---|---:|---:|---|
| UD train (GSD + CSUI) | 514 | 10 | gold |
| IDN POS | 5,453 | 1 | none (missing) |
| Silver trees (`corpus/silver/agreed90.spacy`) | 7,136 | 1 | "the document is one sentence" |

The silver trees are SINGGALANG Wikipedia sentences where our Phase 1 parser and Stanza's GSD parser agree on ≥ 90% of arcs; only the agreed arcs are kept.

Two checks on GSD dev, with 0.4.0:
- **The parser keeps preset sentence boundaries.** With a `senter` before it, the document's sentences are exactly the `senter`'s.
- **The UD model's own `senter` is too weak to use:** sentence F 79.8, against 89.0 from the parser. It is the small `en_core_web_sm`-style model (width 12, depth 1).

So a **standalone `senter`** was trained ([`configs/senter.cfg`](../configs/senter.cfg)):
- the main models' tok2vec (width 96, depth 4), started from the 0.3.0 pretrained weights;
- gold UD documents only.

`assemble.py --senter` puts it before the parser. On GSD dev it scored 93.5, against 89.0 from the parser. GSD dev is the only UD dev set, and it also chose the best checkpoint.

| Variant | UD model | Sentence boundaries |
|---|---|---|
| `pipe-lem` (0.4.0 recipe) | UD + IDN | parser |
| `pipe-lem-sen` | UD + IDN | standalone `senter` |
| `pipe-silver` | UD + IDN + silver trees | parser |
| `pipe-silver-sen` | UD + IDN + silver trees | standalone `senter` |

## Results

Change against `pipe-lem`:

| | Standalone senter | Silver trees | Silver + senter |
|---|---:|---:|---:|
| GSD LAS | +0.09 | **+1.68** | **+1.95** |
| CSUI LAS | −0.10 | **−3.84** | **−3.88** |
| PUD LAS | −0.11 | +0.12 | +0.11 |
| **Average LAS** | −0.04 | **−0.68** | **−0.61** |
| GSD sentence F | **+3.19** | **−3.45** | **+3.19** |
| CSUI sentence F | **−3.52** | −3.40 | **−3.52** |
| PUD sentence F | **−2.45** | −2.76 | **−2.45** |
| Lemma case-insensitive, GSD / CSUI / PUD | ±0 | −0.55 / −1.57 / −1.12 | same as silver |
| UPOS, GSD / CSUI / PUD | ±0 | −0.21 / −0.29 / −0.17 | same as silver |

NER is unchanged; it's the same model throughout.

## Why it didn't work

- **The standalone `senter` learned GSD's style.** UD train is 87% GSD, and the best checkpoint is chosen on GSD dev, the only dev set. It gains on GSD and loses 2.5–3.5 points on CSUI and PUD. The parser's segmentation is more balanced. The GSD dev check couldn't show this.
- **The silver trees carry GSD's conventions.** They are Wikipedia sentences on which a GSD-trained Stanza model agreed with ours. GSD LAS gains 1.7–2.0, while CSUI, whose annotation differs in places, loses 3.9.
- **Untagged silver text costs tagging and lemmas.** The silver documents have heads but no tags, features or lemmas. 165k such tokens dilute the shared tok2vec: UPOS drops 0.2–0.3 and case-insensitive lemma accuracy 0.6–1.6.
- **Pretraining had already captured most of the gain.** Before pretraining, silver trees averaged +2.8 LAS. On top of it they average −0.7. Both add the same kind of extra signal for the parser, so their gains overlap.

## What stays

- `configs/senter.cfg` and `assemble.py --senter`, for later experiments. `weasel run seeds-silver` reruns this study.
- **The parser keeps preset sentence boundaries,** so a better `senter` can be dropped in without retraining the parser.

## Possible follow-ups

- Choose the `senter`'s checkpoint on held-out CSUI as well as GSD dev. CSUI has no dev split, so part of CSUI train would have to be set aside.
- Build silver trees in CSUI's conventions, for example by requiring agreement with a CSUI-trained parser as well. Stanza's CSUI model scored only 54.8 LAS here ([06](06-phase-2.md)), which makes this hard.
