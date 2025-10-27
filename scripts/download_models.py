# scripts/download_models.py
import os
import sys

MODEL = "t5-small"

def download_hf(model_name=MODEL):
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        print(f"Checking HuggingFace model {model_name}...")
        AutoTokenizer.from_pretrained(model_name)
        AutoModelForSeq2SeqLM.from_pretrained(model_name)
        print("HuggingFace model & tokenizer are available.")
    except Exception as e:
        print("Could not download/load HF model (you can still run app with fallback). Error:", e)

def download_spacy():
    try:
        import spacy
        try:
            spacy.load("en_core_web_sm")
            print("spaCy model en_core_web_sm already installed.")
        except Exception:
            print("Downloading en_core_web_sm...")
            try:
                import subprocess
                subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
                print("spaCy model downloaded.")
            except Exception as e:
                print("Failed to download spaCy model:", e)
    except Exception as e:
        print("spaCy not installed; skipping. Install spacy to enable entity extraction. Error:", e)

if __name__ == "__main__":
    download_hf()
    download_spacy()
    print("Done.")
