"""Convert UD Indonesian CoNLL-U files to .spacy.

Usage: python scripts/convert_ud.py ASSETS_UD_DIR OUT_DIR

Decisions (see docs/02-conventions.md):
- Tokens are UD syntactic words, so clitics (-nya, -ku, -mu, -lah, -kah, -pun,
  ku-, kau-) are separate tokens. Their concatenation equals the surface text.
- XPOS is dropped: GSD uses MorphInd tags, CSUI Penn-style tags, PUD none.
  The pipeline learns UPOS + FEATS (morphologizer), lemmas and dependencies.
- No treebank marks document boundaries, so consecutive sentences are grouped
  into pseudo-documents of N sentences to give the sentence segmenter
  boundaries to learn.
- Training sentences that match any frozen test sentence are dropped.
"""

from __future__ import annotations

import sys
from pathlib import Path

import spacy
from spacy.tokens import Doc, DocBin

sys.path.insert(0, str(Path(__file__).parent))
from common import UDSentence, read_conllu, sentence_key  # noqa: E402
from frozen import frozen_keys  # noqa: E402

N_SENTS_PER_DOC = 10


def to_doc(vocab, sents: list[UDSentence]) -> Doc:
    words, spaces, pos, morphs, lemmas, heads, deps, starts = ([] for _ in range(8))
    offset = 0
    for s in sents:
        for i in range(len(s.words)):
            words.append(s.words[i])
            sp = s.spaces[i]
            if i == len(s.words) - 1:
                sp = True  # separate sentences inside a pseudo-document
            spaces.append(sp)
            pos.append(s.upos[i])
            morphs.append("" if s.feats[i] == "_" else s.feats[i])
            lemmas.append(s.lemmas[i])
            h = s.heads[i]
            heads.append(offset + i if h == 0 else offset + h - 1)
            deps.append("ROOT" if s.deps[i] == "root" else s.deps[i])
            starts.append(i == 0)
        offset += len(s.words)
    spaces[-1] = False
    return Doc(vocab, words=words, spaces=spaces, pos=pos, morphs=morphs, lemmas=lemmas,
               heads=heads, deps=deps, sent_starts=starts)


def write(vocab, sents: list[UDSentence], path: Path) -> int:
    db = DocBin(store_user_data=False)
    for i in range(0, len(sents), N_SENTS_PER_DOC):
        db.add(to_doc(vocab, sents[i:i + N_SENTS_PER_DOC]))
    path.parent.mkdir(parents=True, exist_ok=True)
    db.to_disk(path)
    return len(db)


def main(src: Path, out: Path) -> None:
    vocab = spacy.blank("id").vocab
    frozen = frozen_keys()
    train: list[UDSentence] = []
    for name in ["id_gsd-ud-train.conllu", "id_csui-ud-train.conllu"]:
        sents = read_conllu(src / name)
        kept = [s for s in sents if sentence_key(s.words) not in frozen]
        print(f"{name}: {len(sents)} sentences, dropped {len(sents) - len(kept)} matching frozen test sentences")
        train += kept
    n = write(vocab, train, out / "train.spacy")
    print(f"train.spacy: {len(train)} sentences in {n} docs")
    for name, outname in [("id_gsd-ud-dev.conllu", "gsd-dev.spacy"), ("id_gsd-ud-test.conllu", "gsd-test.spacy"),
                          ("id_csui-ud-test.conllu", "csui-test.spacy"), ("id_pud-ud-test.conllu", "pud-test.spacy")]:
        sents = read_conllu(src / name)
        if outname == "gsd-dev.spacy":
            before = len(sents)
            sents = [s for s in sents if sentence_key(s.words) not in frozen]
            print(f"{name}: dropped {before - len(sents)} matching frozen test sentences")
        n = write(vocab, sents, out / outname)
        print(f"{outname}: {len(sents)} sentences in {n} docs")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
