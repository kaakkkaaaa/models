set -e
cd /content/absa-train
pip install -q "setfit==1.2.0" "spacy>=3.8.18,<3.9" 2>&1 | tail -2
python3 -c "from huggingface_hub import hf_hub_download as d; print(d('firqaaa/id_core_web_lg','id_core_web_lg-0.1.0-py3-none-any.whl',local_dir='.'))"
pip install -q ./id_core_web_lg-0.1.0-py3-none-any.whl 2>&1 | tail -1
python3 -m spacy download en_core_web_lg -q 2>&1 | tail -1
python3 -c "
import spacy, setfit, torch, transformers, sentence_transformers as st
nlp=spacy.load('id_core_web_lg'); print([(t.text,t.pos_) for t in nlp('Daya tahan baterainya bagus.')])
print('setfit',setfit.__version__,'spacy',spacy.__version__,'torch',torch.__version__,'transformers',transformers.__version__,'st',st.__version__,'cuda',torch.cuda.is_available())"
