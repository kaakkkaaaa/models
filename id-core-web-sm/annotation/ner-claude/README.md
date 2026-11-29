# Claude-annotated NER dev and training data

18-label NER annotations by Claude (Anthropic), **not human-verified**. They follow the guideline in [docs/03-ner-guideline.md](../../docs/03-ner-guideline.md) (v0.2). How they were made, and what they do for the model: [docs/12-ner18-claude-data.md](../../docs/12-ner18-claude-data.md).

| File | Sentences | Entities | Use |
|---|---:|---:|---|
| `dev/ner18-dev.claude.final.jsonl` | 740 (UD GSD dev + 200 UD CSUI train sentences held out from NER training) | 2,100 | Choosing NER checkpoints and variants |
| `train/ud-train.claude.jsonl` | 2,000 (UD GSD and CSUI train) | 5,357 | NER training, from 0.5.0 on |

- `dev/gsd-dev.jsonl`, `dev/csui-heldout.jsonl` and `train/ud-train.jsonl` hold the exported sentences without annotations (`weasel run export-ner18-claude`).
- `work/` holds every pass: the instructions given to the annotators (`INSTRUCTIONS.md`, `REVIEW.md`), the chunk inputs, the raw entity strings (`*.raw.jsonl`), the resolved offsets and the reviewed dev files (`*.final.jsonl`).

Every sentence that shares a run of 5 words with a UD test sentence (GSD, CSUI or PUD) was dropped before annotation, so none of this text overlaps the frozen test sets.

## Source and licence

The text is from Universal Dependencies release 2.19: UD Indonesian-GSD (McDonald et al. 2013; Zeman; Alfina et al.) and UD Indonesian-CSUI (Alfina et al. 2020; Dinakaramani et al. 2015), both CC BY-SA 4.0. The annotations are shared under the same licence (ShareAlike).
