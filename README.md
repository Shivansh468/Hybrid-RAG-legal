# Hybrid-RAG for Regional Legal Corpora

Status: scaffold + ingestion spike only. No results exist.

## Colab setup (cells)
```
from google.colab import drive; drive.mount('/content/drive')
!git clone <YOUR_REPO_URL> /content/hybrid-rag-legal
%cd /content/hybrid-rag-legal
!apt-get -q install -y tesseract-ocr   # add tesseract-ocr-hin if Hindi
!pip -q install -r requirements.txt
```
Put PDFs in data/raw_pdfs/ then: `!python scripts/00_ingest_spike.py`
API key: use Colab Secrets (GEMINI_API_KEY), never commit .env.
