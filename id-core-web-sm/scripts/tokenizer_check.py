"""Score spaCy's default Indonesian tokenizer against UD gold syntactic words.

Usage: python scripts/tokenizer_check.py ASSETS_UD_DIR OUT_JSON

Reports token precision/recall/F per treebank and the most frequent error
types, so the Phase 1 clitic-splitting tokenizer has a number to beat.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import spacy
from spacy.scorer import Scorer
from spacy.tokens import Doc
from spacy.training import Example

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402


def main(src: Path, out: Path) -> None:
    nlp = spacy.blank("id")
    result = {}
    for f in sorted(src.glob("*.conllu")):
        examples, errors, text_mismatch = [], collections.Counter(), 0
        for s in read_conllu(f):
            gold = Doc(nlp.vocab, words=s.words, spaces=s.spaces)
            if gold.text.strip() != s.text.strip():
                text_mismatch += 1
                continue
            pred = nlp.make_doc(gold.text)
            eg = Example(pred, gold)
            examples.append(eg)
            gold_spans = {(t.idx, t.idx + len(t)) for t in gold}
            for t in pred:
                if (t.idx, t.idx + len(t)) not in gold_spans:
                    g = " ".join(x.text for x in gold if x.idx < t.idx + len(t) and x.idx + len(x) > t.idx)
                    errors[f"{t.text} -> {g}"] += 1
        scores = Scorer.score_tokenization(examples)
        result[f.stem] = {
            "sentences": len(examples),
            "skipped_text_mismatch": text_mismatch,
            **{k: round(v, 4) for k, v in scores.items()},
            "top_errors": errors.most_common(25),
        }
        print(f"{f.stem}: P={scores['token_p']:.4f} R={scores['token_r']:.4f} F={scores['token_f']:.4f} "
              f"(skipped {text_mismatch})")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
