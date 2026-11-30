# Claude-annotated NER dev and training data

18-label NER annotations by Claude (Anthropic), **not human-verified**. They follow the guideline in [docs/03-ner-guideline.md](../../docs/03-ner-guideline.md) (v0.2). How they were made, and what they do for the model: [docs/12-ner18-claude-data.md](../../docs/12-ner18-claude-data.md).

| File | Sentences | Entities | Use |
|---|---:|---:|---|
| `dev/ner18-dev.claude.final.jsonl` | 740 (UD GSD dev + 200 UD CSUI train sentences held out from NER training) | 2,100 | Choosing NER checkpoints and variants |
| `train/ud-train.claude.jsonl` | 2,000 (UD GSD and CSUI train) | 5,357 | NER training, from 0.5.0 on |
| `train2/gsd-rest.claude.jsonl` | 2,675 (the remaining UD GSD train sentences) | 7,144 | NER training, from 0.6.0 on |
| `train2/wiki-targeted.claude.jsonl` | 2,000 (Indonesian Wikipedia, picked by cue words for PRODUCT, EVENT, WORK_OF_ART, LAW and FAC) | 8,534 | NER training, from 0.6.0 on |

- `dev/gsd-dev.jsonl`, `dev/csui-heldout.jsonl`, `train/ud-train.jsonl` and `train2/*.jsonl` (without `.claude`) hold the exported sentences without annotations (`weasel run export-ner18-claude`, `export-ner18-claude-more`).
- `work/` holds every pass: the instructions given to the annotators (`INSTRUCTIONS.md`, `REVIEW.md`), the chunk inputs, the raw entity strings (`*.raw.jsonl`), the resolved offsets and the reviewed dev files (`*.final.jsonl`).

Every sentence that shares a run of 5 words with a UD test sentence (GSD, CSUI or PUD) was dropped before annotation, and for `train2/` also with any sentence of the frozen NER test sets (NERGRIT, NER UI, NER UGM, NERP, Luthfi). So none of this text overlaps the frozen test sets.

## Source and licence

The text is from Universal Dependencies release 2.19: UD Indonesian-GSD (McDonald et al. 2013; Zeman; Alfina et al.) and UD Indonesian-CSUI (Alfina et al. 2020; Dinakaramani et al. 2015), both CC BY-SA 4.0. The `wiki-targeted` sentences are from Indonesian Wikipedia (CC BY-SA 3.0 / 4.0). The annotations are shared under the same licences (ShareAlike).
