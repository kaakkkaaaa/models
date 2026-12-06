---
title: Indonesian ABSA (SetFit)
emoji: 🍜
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12"
app_file: app.py
pinned: false
license: cc-by-nc-sa-4.0
short_description: Aspect-based sentiment analysis for Indonesian reviews
models:
- firqaaa/setfit-absa-indo-sentence-bert-base-restaurants-aspect
- firqaaa/setfit-absa-indo-sentence-bert-base-restaurants-polarity
- firqaaa/setfit-absa-indo-sentence-bert-base-laptops-aspect
- firqaaa/setfit-absa-indo-sentence-bert-base-laptops-polarity
- firqaaa/indo-sentence-bert-base
datasets:
- firqaaa/setfit-absa-semeval-restaurants-id
- firqaaa/setfit-absa-semeval-laptops-id
---

# Indonesian aspect-based sentiment analysis (SetFit)

A demo of the SetFit ABSA models for Indonesian restaurant and laptop reviews. Type a review; the app highlights each aspect and its sentiment (positive, negative, neutral or conflict).

The models were trained on [`firqaaa/indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base) with a machine translation of SemEval-2014 Task 4, following the [SetFit ABSA guide](https://huggingface.co/docs/setfit/how_to/absa). See the model cards for results and limitations. Aspect candidates come from the spaCy model [`id_core_web_lg`](https://huggingface.co/firqaaa/id_core_web_lg), which is licensed CC BY-NC-SA 4.0 for research use only.
