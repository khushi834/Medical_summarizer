# Medical Summarizer

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

A full-stack application that allows users to securely log in, submit medical consultation notes, and receive AI-generated summaries and key term extractions. Built with **FastAPI**, **Streamlit**, and **Hugging Face Transformers**, this tool streamlines clinical documentation and enhances medical understanding.

---

## Features

- **User Authentication** — Secure signup/login with JWT tokens and hashed passwords  
- **Record Management** — Create, view, and update medical records  
- **AI Summarization** — Uses `t5-small` model to generate concise summaries  
- **Entity Extraction** — Identifies symptoms, medications, and diagnoses using spaCy and regex  
- **Frontend Dashboard** — Interactive Streamlit interface for managing records

---

## Tech Stack

| Layer        | Tools Used                          |
|--------------|-------------------------------------|
| Backend      | FastAPI, SQLAlchemy, SQLite         |
| Frontend     | Streamlit                           |
| NLP          | Hugging Face Transformers, spaCy    |
| Auth         | JWT (`python-jose`), `passlib`      |
| Environment  | Python 3.12, `requirements.txt`     |

---

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/medical-summarizer.git
cd medical-summarizer
```

### 2. Create a Virtual Environment
```bash
python -m venv med_summ
med_summ\Scripts\activate  # On Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download NLP Models
```bash
python setup_models.py
```

### 5. Run the Backend
```bash
uvicorn backend.main:app --reload
```

### 6. Run the Frontend
```bash
streamlit run frontend/app.py
```

---

## Project Structure

```
medical-summarizer/
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── auth.py
│   ├── summarizer.py
│   ├── database.py
├── frontend/
│   └── app.py
├── setup_models.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

---

## Testing (Optional)

To run tests (if added):
```bash
pytest
```

---

## License

This project is open-source and available under the [MIT License](LICENSE).

---

## Author
**Khushi Saldi** — Backend & NLP Developer
