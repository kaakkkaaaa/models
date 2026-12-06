# SetFit ABSA for Indonesian

A reproduction of the [SetFit ABSA guide](https://huggingface.co/docs/setfit/how_to/absa) (aspect-based sentiment analysis) in Indonesian. SemEval-2014 Task 4 has no Indonesian version, so the English data was machine-translated first, with each aspect span aligned to the translated sentence.

## Language and data

- **Language:** Indonesian (`id`)
- **Data:** SemEval-2014 Task 4 restaurant and laptop reviews, translated from [`tomaarsen/setfit-absa-semeval-restaurants`](https://huggingface.co/datasets/tomaarsen/setfit-absa-semeval-restaurants) and [`-laptops`](https://huggingface.co/datasets/tomaarsen/setfit-absa-semeval-laptops) with `gemma3:12b-it-qat` (Ollama, on a Colab T4). Nobody checked the translations by hand.

  | Dataset | train | test |
  |---|---:|---:|
  | [`firqaaa/setfit-absa-semeval-restaurants-id`](https://huggingface.co/datasets/firqaaa/setfit-absa-semeval-restaurants-id) | 3,682 | 1,127 |
  | [`firqaaa/setfit-absa-semeval-laptops-id`](https://huggingface.co/datasets/firqaaa/setfit-absa-semeval-laptops-id) | 2,349 | 652 |

  The source's test split has no labels. The test labels here come from the official SemEval-2014 gold test files, matched on the English sentence, span and occurrence.

## Source

- **Guide:** [SetFit ABSA](https://huggingface.co/docs/setfit/how_to/absa), `setfit==1.2.0`
- **Reference model:** [`tomaarsen/setfit-absa-bge-small-en-v1.5-restaurants-aspect`](https://huggingface.co/tomaarsen/setfit-absa-bge-small-en-v1.5-restaurants-aspect) / [`-polarity`](https://huggingface.co/tomaarsen/setfit-absa-bge-small-en-v1.5-restaurants-polarity), whose hyperparameters were followed
- **Base model:** [`firqaaa/indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base)
- **Aspect candidates:** [`id_core_web_lg`](https://huggingface.co/firqaaa/id_core_web_lg) 0.1.0 from [spacy/](../spacy/) (CC BY-NC-SA 4.0, research only, so the models carry the same license)

## Result

Accuracy on the test split with the gold labels, as reported by `AbsaTrainer.evaluate()`:

| Model | Train rows | Aspect | Polarity |
|---|---:|---:|---:|
| [restaurants, few-shot](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-restaurants-fewshot-aspect) | 128 | 0.840 | 0.716 |
| [restaurants, full](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-restaurants-aspect) | 3,317 | 0.919 | 0.797 |
| [laptops, few-shot](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-laptops-fewshot-aspect) | 128 | 0.868 | 0.702 |
| [laptops, full](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-laptops-aspect) | 2,098 | 0.924 | 0.742 |

The English reference card reports aspect 0.862 and polarity 0.749 on its own evaluation rows, so the numbers are not directly comparable. Both metrics start from the gold aspect spans, so they are not end-to-end scores: at inference time only runs of nouns can be aspects, and that covers about 51-54% of the gold test aspects.

Differences from the reference: batch size 128 for few-shot and 64 for full data (256 does not fit on a 16 GB T4), and the full-data runs use 1 epoch with `num_iterations=10`, because training on every oversampled pair would take days.

Demo: [Space `firqaaa/setfit-absa-indonesian`](https://huggingface.co/spaces/firqaaa/setfit-absa-indonesian) (ZeroGPU).

## Layout

| Folder | Contents |
|---|---|
| [translation/](translation/) | Making the datasets |
| [training/](training/) | Training, model cards and a prediction demo |
| [space/](space/) | The Gradio app for the Hugging Face Space |

### translation/

Run in this order for each domain. The scripts need an Ollama server with `gemma3:12b-it-qat` (`--host`).

1. `translate_absa.py SRC_DIR OUT_DIR`: translate each sentence once, then extract each aspect span from the translation and recount `ordinal`.
2. `refine_yang.py OUT_DIR`: narrow spans that still carry a `yang` clause (`staf yang ramah` for *staff*).
3. `fix_passes.py IN_DIR OUT_DIR SRC_DIR`: check the occurrence when a span appears more than once, and recover dropped rows.
4. `finalise_fixes.py FIXED_DIR NAME`: final ordinal rules and the hand-checked decisions.
5. `add_test_labels.py DATA_DIR GOLD_XML`: fill the test labels from `{Restaurants,Laptops}_Test_Gold.xml`.
6. `make_cards.py ROOT`: write the dataset cards.

### training/

- `setup_vm.sh`: install `setfit`, spaCy and `id_core_web_lg` on a Colab VM.
- `train_absa.py --domain {restaurants,laptops} --mode {fewshot,full} --batch {128,64} --out DIR`: train and evaluate one aspect + polarity pair.
- `make_model_cards.py RUN_DIR`: finish the generated model cards before upload.
- `demo_predict.py {restaurants,laptops}`: print predictions next to the gold labels for a few test sentences.

The data and trained models are not stored here; they are on the Hugging Face Hub.
