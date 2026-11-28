"""Concatenate .spacy files into one, in the order given.

Usage: python scripts/concat_docbins.py OUT.spacy IN.spacy [IN.spacy ...]
"""

import sys

import spacy
from spacy.tokens import DocBin

vocab = spacy.blank("id").vocab
out = DocBin()
for f in sys.argv[2:]:
    for doc in DocBin().from_disk(f).get_docs(vocab):
        out.add(doc)
out.to_disk(sys.argv[1])
print(f"{len(out)} docs -> {sys.argv[1]}")
