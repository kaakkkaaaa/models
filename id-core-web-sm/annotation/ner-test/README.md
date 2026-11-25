# NER-18 test batches

The sentences to annotate for the 18-label NER test set. How to annotate: [docs/04-test-sets.md](../../docs/04-test-sets.md). The guideline is in [docs/03-ner-guideline.md](../../docs/03-ner-guideline.md).

The `batch-*.jsonl` files are frozen (hashed in `manifests/frozen-test-sets.sha256`). Don't edit them. Annotations go in `annotated/`.

## Source and licence

The sentence text comes from Universal Dependencies release 2.19 test splits, redistributed under the treebanks' licences:

| File | Treebank | Licence |
|---|---|---|
| `batch-1-gsd-test.jsonl` | UD Indonesian-GSD (McDonald et al. 2013; Zeman; Alfina et al.) | CC BY-SA 4.0 |
| `batch-2-csui-test.jsonl` | UD Indonesian-CSUI (Alfina et al. 2020; Dinakaramani et al. 2015) | CC BY-SA 4.0 |
| `batch-3-pud-test.jsonl` | UD Indonesian-PUD (Zeman et al. 2017; Alfina et al. 2019) | CC BY-SA 3.0 |

Annotations added to these sentences are shared under the same licence (ShareAlike).
