# backend/app/summarizer.py
import logging, re
from typing import Tuple

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

_transformers_ok = False
_spacy_ok = False
_summarizer_pipeline = None
_nlp = None

# Try to import transformers pipeline
try:
    from transformers import pipeline
    _transformers_ok = True
except Exception as e:
    logger.info("Transformers not available (will fallback): %s", e)
    _transformers_ok = False

if _transformers_ok:
    def _load_pipeline():
        global _summarizer_pipeline
        if _summarizer_pipeline is None:
            # t5-small is light; if torch is missing pipeline may raise
            _summarizer_pipeline = pipeline("summarization", model="t5-small", tokenizer="t5-small", framework="pt")
        return _summarizer_pipeline
    logger.info("Transformers available - pipeline will be lazy-loaded.")

# Try to import spaCy
try:
    import spacy
    _nlp = spacy.load("en_core_web_sm")
    _spacy_ok = True
    logger.info("spaCy loaded: en_core_web_sm")
except Exception as e:
    _nlp = None
    _spacy_ok = False
    logger.info("spaCy not available (will fallback): %s", e)

def summarize_text(text: str, max_length: int = 120, min_length: int = 30) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    if _transformers_ok:
        try:
            pipe = _load_pipeline()
            out = pipe(text, max_length=max_length, min_length=min_length, do_sample=False)
            return out[0]["summary_text"].strip()
        except Exception as e:
            logger.warning("HF summarizer runtime error: %s", e)
    # fallback - first 2-3 sentences
    sents = re.split(r'(?<=[.!?])\s+', text)
    return " ".join(sents[:3]).strip()

def extract_key_terms(text: str) -> dict:
    res = {"symptoms": [], "medications": [], "diagnoses": []}
    if not text:
        return res
    try:
        if _spacy_ok and _nlp:
            doc = _nlp(text)
            symptom_keywords = {
                "pain", "fever", "cough", "headache", "fatigue", "nausea",
                "dizziness", "weakness", "breathlessness", "sore throat", "vomiting", "rash"
            }
            for ent in doc.ents:
                lbl = ent.label_.lower()
                t = ent.text.strip()
                if "drug" in lbl or "product" in lbl or "med" in lbl or lbl in ("drug", "medication"):
                    if t not in res["medications"]:
                        res["medications"].append(t)
                elif "disease" in lbl or "condition" in lbl or lbl in ("disease","diagnosis"):
                    if t not in res["diagnoses"]:
                        res["diagnoses"].append(t)
            for chunk in doc.noun_chunks:
                txt = chunk.text.lower()
                for kw in symptom_keywords:
                    if kw in txt and chunk.text.strip() not in res["symptoms"]:
                        res["symptoms"].append(chunk.text.strip())
    except Exception as e:
        logger.warning("spaCy extraction failed: %s", e)

    # regex heuristics fallback
    try:
        meds = re.findall(r'([A-Z][a-zA-Z0-9\-]{2,}(?:\s+\d+\s*mg|\s+tab(?:let)?))', text, flags=re.IGNORECASE)
        for m in meds:
            if m not in res["medications"]:
                res["medications"].append(m)
        symptom_matches = re.findall(r'(?:complains of|presenting with|symptoms?:)\s*([A-Za-z0-9,\s-]+)', text, flags=re.IGNORECASE)
        for group in symptom_matches:
            parts = [p.strip() for p in re.split(r',|and', group) if p.strip()]
            for p in parts:
                if p not in res["symptoms"]:
                    res["symptoms"].append(p)
    except Exception as e:
        logger.warning("Regex extraction error: %s", e)

    # deduplicate & trim
    for k in res:
        seen = []
        for it in res[k]:
            it2 = it.strip()
            if it2 and it2 not in seen:
                seen.append(it2)
        res[k] = seen[:15]
    return res

def summarize_and_extract(text: str) -> Tuple[str, dict]:
    summary = summarize_text(text)
    keys = extract_key_terms(text)
    return summary, keys
