# Sentence-BERT for Indonesian

An Indonesian [Sentence-BERT](https://arxiv.org/abs/1908.10084) model, [`firqaaa/indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base) (September 2022). It maps sentences to 768-dimensional vectors for semantic search, clustering and similarity, and is the base model of the [SetFit ABSA models](../setfit-absa/) in this repository.

The training script that produced it was not kept. [training/train_sbert.py](training/train_sbert.py) is a **reconstruction** written on 2026-12-06. The published weights are not changed by anything in this folder.

## Language and data

- **Language:** Indonesian (`id`)
- **Training data:** unknown. The model card gives 19,644 batches of 16 per epoch, so about 314k training examples. The loss and data loader match SBERT's NLI triplet recipe, so it was most likely NLI-style (anchor, positive, hard negative) data.

## Source

- **Paper:** Reimers and Gurevych 2019, *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*
- **Reference code:** sentence-transformers [`examples/training/nli/training_nli_v2.py`](https://github.com/UKPLab/sentence-transformers/blob/v2.2.2/examples/training/nli/training_nli_v2.py) at v2.2.2, the version the model was saved with
- **Base model:** [`indobenchmark/indobert-base-p1`](https://huggingface.co/indobenchmark/indobert-base-p1)

## Result

The model card reports no evaluation, and none has been run here yet.

## Layout

| Folder | Contents |
|---|---|
| [training/](training/) | `train_sbert.py`: training with MultipleNegativesRankingLoss (reconstruction), with the known and assumed settings |
