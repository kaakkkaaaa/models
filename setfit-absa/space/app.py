"""Gradio demo: aspect-based sentiment analysis for Indonesian restaurant and laptop reviews (SetFit ABSA)."""

import spaces  # ZeroGPU; must be imported before torch
import gradio as gr
from setfit import AbsaModel

REPO = "firqaaa/setfit-absa-indo-sentence-bert-base-{}"
DOMAINS = {"Restaurant": "restaurants", "Laptop": "laptops"}
COLORS = {"positive": "#22c55e", "negative": "#ef4444", "neutral": "#9ca3af", "conflict": "#f59e0b"}

MODELS = {
    d: AbsaModel.from_pretrained(f"{REPO.format(d)}-aspect", f"{REPO.format(d)}-polarity", spacy_model="id_core_web_lg")
    for d in DOMAINS.values()
}
for m in MODELS.values():
    m.to("cuda")  # ZeroGPU attaches a GPU only inside @spaces.GPU functions


@spaces.GPU(duration=20)
def analyse(text: str, domain: str):
    """Same steps as AbsaModel.predict, but keeps the character offsets of each aspect for highlighting."""
    text = (text or "").strip()
    if not text:
        return [], []
    model = MODELS[DOMAINS[domain]]
    docs, aspects_list = model.aspect_extractor([text])  # spaCy: runs of NOUN/PROPN tokens
    found = []
    if aspects_list[0]:
        aspects_list = model.aspect_model(docs, aspects_list)  # keep the candidates that are aspects
        if aspects_list[0]:
            polarities = model.polarity_model(docs, aspects_list)[0]
            doc = docs[0]
            found = [(doc[s].start_char, doc[s].end_char, str(p)) for s, p in zip(aspects_list[0], polarities)]

    highlighted, pos = [], 0
    for start, end, polarity in sorted(found):
        if start > pos:
            highlighted.append((text[pos:start], None))
        highlighted.append((text[start:end], polarity))
        pos = end
    if pos < len(text):
        highlighted.append((text[pos:], None))
    table = [[text[s:e], p] for s, e, p in found]
    return highlighted, table


DESCRIPTION = """
# Indonesian aspect-based sentiment analysis

Type an Indonesian review. The model finds the **aspects** it talks about (food, service, battery, screen, …) and the **sentiment** towards each one: positive, negative, neutral or conflict.

How it works, following the [SetFit ABSA guide](https://huggingface.co/docs/setfit/how_to/absa):
1. [`id_core_web_lg`](https://huggingface.co/firqaaa/id_core_web_lg) (spaCy) proposes runs of nouns as aspect candidates;
2. a SetFit model keeps the candidates that are real aspects;
3. a second SetFit model classifies the sentiment of each aspect.

Models: restaurants [aspect](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-restaurants-aspect) / [polarity](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-restaurants-polarity), laptops [aspect](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-laptops-aspect) / [polarity](https://huggingface.co/firqaaa/setfit-absa-indo-sentence-bert-base-laptops-polarity), trained on [`indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base) with a machine translation of SemEval-2014 Task 4 ([restaurants](https://huggingface.co/datasets/firqaaa/setfit-absa-semeval-restaurants-id), [laptops](https://huggingface.co/datasets/firqaaa/setfit-absa-semeval-laptops-id)).
"""

LIMITS = """
**Limitations.** The training data is machine-translated from English reviews, so slang and idioms (*juara*, *mantap*) are often missed. Only nouns can be aspects: an aspect such as *berfungsi* is never found. The tokenizer splits off *-nya*, so aspects appear without it (*baterai* for *baterainya*), and sometimes a word with *-nya* at the start of a sentence is missed. Research use only (CC BY-NC-SA 4.0, inherited from `id_core_web_lg`).
"""

EXAMPLES = [
    ["Pelayannya ramah dan sigap, tapi harga minumannya mahal sekali.", "Restaurant"],
    ["Kami memesan daging domba yang matangnya pas sekali dan rasanya luar biasa.", "Restaurant"],
    ["Pelayanannya lambat, tetapi makanannya enak dan porsinya besar.", "Restaurant"],
    ["Keyboard laptop ini empuk dan nyaman dipakai mengetik seharian.", "Laptop"],
    ["Daya tahan baterainya bagus, tetapi kipasnya berisik sekali saat bermain game.", "Laptop"],
    ["Layanan purnajual mereka lambat menanggapi keluhan saya.", "Laptop"],
]

with gr.Blocks(title="Indonesian ABSA (SetFit)") as demo:
    gr.Markdown(DESCRIPTION)
    with gr.Row():
        with gr.Column():
            text = gr.Textbox(label="Review (Indonesian)", lines=3, placeholder="Makanannya enak, tetapi pelayanannya lambat.")
            domain = gr.Radio(list(DOMAINS), value="Restaurant", label="Model")
            button = gr.Button("Analyse", variant="primary")
        with gr.Column():
            highlighted = gr.HighlightedText(label="Aspects", color_map=COLORS, show_legend=True)
            table = gr.Dataframe(headers=["aspect", "sentiment"], label="Predictions", interactive=False)
    gr.Examples(EXAMPLES, inputs=[text, domain], outputs=[highlighted, table], fn=analyse, cache_examples=False)
    gr.Markdown(LIMITS)
    button.click(analyse, [text, domain], [highlighted, table])
    text.submit(analyse, [text, domain], [highlighted, table])

if __name__ == "__main__":
    demo.launch()
