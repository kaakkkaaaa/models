"""Gradio demo of the Indonesian spaCy pipelines id_core_web_sm, _md, _lg and _trf."""

import importlib.util
import os

import spaces  # ZeroGPU; must be imported before torch
import gradio as gr
import spacy
from spacy import displacy

# All four packages ship the same custom code (tokenizer, lemma fallback, rule NER) and register it under the same
# names, so only one of them can be imported per process. Import it once, then load each pipeline from its data folder.
import id_core_web_sm  # noqa: F401  (registers id_ud_tokenizer.v1, id_lemma_fallback, id_rule_ner)

PIPELINES = {
    "id_core_web_sm": "smallest and fastest",
    "id_core_web_md": "sm + word vectors",
    "id_core_web_lg": "500,000 word vectors; slightly better tagging and parsing",
    "id_core_web_trf": "IndoBERT transformer; much better NER, weaker tagging and parsing than sm",
}
MAX_CHARS = 2000

# Entity colours as (light theme, dark theme) pairs from one hue family each: pastel backgrounds with dark text in
# the light theme, deep backgrounds with light text in the dark theme. Applied through CSS variables, so the
# highlights follow the Hugging Face / Gradio theme.
ENT_COLORS = {
    "PERSON": ("#fde68a", "#78350f"), "NORP": ("#fed7aa", "#7c2d12"), "FAC": ("#e9d5ff", "#581c87"),
    "ORG": ("#bfdbfe", "#1e3a8a"), "GPE": ("#bbf7d0", "#14532d"), "LOC": ("#a7f3d0", "#064e3b"),
    "PRODUCT": ("#fbcfe8", "#831843"), "EVENT": ("#fecaca", "#7f1d1d"), "WORK_OF_ART": ("#ddd6fe", "#4c1d95"),
    "LAW": ("#e2e8f0", "#334155"), "LANGUAGE": ("#a5f3fc", "#164e63"), "DATE": ("#c7d2fe", "#312e81"),
    "TIME": ("#bae6fd", "#0c4a6e"), "PERCENT": ("#fef08a", "#713f12"), "MONEY": ("#d9f99d", "#365314"),
    "QUANTITY": ("#99f6e4", "#134e4a"), "ORDINAL": ("#f5d0fe", "#701a75"), "CARDINAL": ("#e7e5e4", "#44403c"),
}
CSS = (
    ":root { --ent-fg: #111827; " + " ".join(f"--ent-{k}: {v[0]};" for k, v in ENT_COLORS.items()) + " }\n"
    ".dark { --ent-fg: #f9fafb; " + " ".join(f"--ent-{k}: {v[1]};" for k, v in ENT_COLORS.items()) + " }\n"
    ".ent-view mark.entity { color: var(--ent-fg) !important; }\n"
    ".ent-view, .dep-view { font-size: 1.05em; }\n"
    ".dep-view .displacy-tag { opacity: 0.6; }\n"
)
ENT_OPTIONS = {"colors": {k: f"var(--ent-{k})" for k in ENT_COLORS}}


def data_dir(package: str) -> str:
    root = os.path.dirname(importlib.util.find_spec(package).origin)
    return next(os.path.join(root, d) for d in sorted(os.listdir(root)) if d.startswith(package + "-"))


NLP = {name: spacy.load(data_dir(name)) for name in PIPELINES}
LABELS = {name: f"{name} {nlp.meta['version']} ({PIPELINES[name]})" for name, nlp in NLP.items()}
BY_LABEL = {label: name for name, label in LABELS.items()}


def parse(name: str, text: str):
    return NLP[name](text)


@spaces.GPU(duration=15)
def parse_trf(text: str):
    # The transformer runs on the CPU too; ZeroGPU needs at least one @spaces.GPU function, and only trf is heavy.
    return NLP["id_core_web_trf"](text)


def analyse(text: str, label: str, compact: bool):
    text = (text or "").strip()[:MAX_CHARS]
    if not text:
        return "", "", [], []
    name = BY_LABEL[label]
    doc = parse_trf(text) if name == "id_core_web_trf" else parse(name, text)

    ent_html = (f'<div class="ent-view">{displacy.render(doc, style="ent", page=False, options=ENT_OPTIONS)}</div>'
                if doc.ents else "<p><i>No entities found.</i></p>")
    # currentColor + transparent background: the tree is drawn in the theme's text colour in light and dark mode.
    dep_options = {"distance": 90 if compact else 120, "compact": compact, "color": "currentColor",
                   "bg": "transparent", "font": "inherit"}
    dep_svgs = [displacy.render(sent.as_doc(), style="dep", page=False, options=dep_options) for sent in doc.sents]
    dep_html = "".join(f'<div class="dep-view" style="overflow-x:auto; margin-bottom:1em">{svg}</div>' for svg in dep_svgs)
    ents = [[e.text, e.label_, spacy.explain(e.label_) or ""] for e in doc.ents]
    tokens = [[t.i, t.text, t.lemma_, t.pos_, str(t.morph), t.dep_, f"{t.head.text} ({t.head.i})"] for t in doc]
    return ent_html, dep_html, ents, tokens


DESCRIPTION = """
# Indonesian spaCy pipelines

Type Indonesian text and pick a pipeline. Each pipeline tokenizes, tags parts of speech and morphology, lemmatizes, parses dependencies and finds named entities (18 OntoNotes-style types: PERSON, GPE, ORG, DATE, MONEY, …).

Pipelines: [`id_core_web_sm`](https://huggingface.co/firqaaa/id_core_web_sm), [`id_core_web_md`](https://huggingface.co/firqaaa/id_core_web_md), [`id_core_web_lg`](https://huggingface.co/firqaaa/id_core_web_lg) and [`id_core_web_trf`](https://huggingface.co/firqaaa/id_core_web_trf), built in the style of spaCy's English `en_core_web_*`. See the model cards for training data and scores.
"""

LIMITS = """
**Notes.** The NER test set is LLM-annotated, not hand-checked, so treat the model cards' NER scores as approximate. Input is cut at 2,000 characters. Research use only: the pipelines are licensed CC BY-NC-SA 4.0, because their training data includes non-commercial corpora.

```bash
pip install https://huggingface.co/firqaaa/id_core_web_sm/resolve/main/id_core_web_sm-0.6.1-py3-none-any.whl
```

```python
import spacy
nlp = spacy.load("id_core_web_sm")
```
"""

EXAMPLES = [
    "Susi Susanti meraih medali emas Olimpiade Barcelona 1992 untuk Indonesia. Bandara Internasional Yogyakarta di "
    "Kabupaten Kulon Progo diresmikan pada 28 Agustus 2020 dengan biaya Rp 11 triliun.",
    "Candi Borobudur di Magelang dibangun pada abad ke-9 oleh Dinasti Syailendra.",
    "Danau Toba di Sumatera Utara adalah danau vulkanik terbesar di dunia dengan luas sekitar 1.130 kilometer persegi.",
    "Rendang dari Sumatera Barat dinobatkan sebagai makanan terenak di dunia oleh CNN pada tahun 2011.",
    "Rudy Hartono menjuarai All England delapan kali, tujuh di antaranya berturut-turut dari 1968 hingga 1974.",
]

with gr.Blocks(title="Indonesian spaCy pipelines") as demo:
    gr.Markdown(DESCRIPTION)
    with gr.Row():
        with gr.Column(scale=3):
            text = gr.Textbox(label="Text (Indonesian)", lines=4, value=EXAMPLES[0])
        with gr.Column(scale=2):
            model = gr.Radio(list(LABELS.values()), value=LABELS["id_core_web_sm"], label="Pipeline")
            compact = gr.Checkbox(label="Compact dependency tree", value=False)
            button = gr.Button("Analyse", variant="primary")
    with gr.Tab("Entities"):
        ent_html = gr.HTML()
        ents = gr.Dataframe(headers=["entity", "label", "meaning"], label="Entities", interactive=False)
    with gr.Tab("Dependencies"):
        dep_html = gr.HTML()
    with gr.Tab("Tokens"):
        tokens = gr.Dataframe(headers=["i", "token", "lemma", "POS", "morphology", "dep", "head"],
                              label="Tokens", interactive=False, wrap=True)
    gr.Examples([[e] for e in EXAMPLES], inputs=[text])
    gr.Markdown(LIMITS)

    outputs = [ent_html, dep_html, ents, tokens]
    for trigger in (button.click, text.submit, model.change, compact.change):
        trigger(analyse, [text, model, compact], outputs)
    demo.load(analyse, [text, model, compact], outputs)

if __name__ == "__main__":
    demo.launch(css=CSS)
