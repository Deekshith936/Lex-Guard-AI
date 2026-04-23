# LexGuard AI

LexGuard AI is a production-ready, GenAI-powered contract clause risk analyser. It allows users to upload contract documents (.docx, .pdf, .txt), automatically extracts and segments the text into distinct clauses, and evaluates the risk level of each clause using a fine-tuned Legal-BERT model. 

The application provides a comprehensive risk assessment, including an overall document risk score, color-coded clause classification (Critical, High, Medium, Low), confidence scores, and visual risk distributions. It utilizes zero synthetic data, being trained entirely on the real-world CUAD v1 dataset containing thousands of expert-annotated legal clauses.

## Architecture

```text
+---------------------+      +----------------------+      +----------------------+
|                     |      |                      |      |                      |
|    Frontend (SPA)   |      |    FastAPI Server    |      |    ML Inference      |
|  HTML/CSS/JS/Chart  +----->+  backend/main.py     +----->+ backend/model/       |
|                     | POST |                      |      | predict.py           |
+---------------------+      +----------+-----------+      +----------+-----------+
                                        |                             |
                                        | 1. Extract Text             | 3. Legal-BERT
                                        v                             v
                             +----------+-----------+      +----------+-----------+
                             |                      |      |                      |
                             | backend/utils/       |      | ./lexguard_model/    |
                             | file_reader.py &     |      | (Fine-tuned model)   |
                             | clause_splitter.py   |      |                      |
                             +----------------------+      +----------------------+
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd lexguard-ai
   ```

2. **Install dependencies:**
   It is recommended to use a virtual environment.
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Train the Model:**
   This step will download the CUAD dataset, fine-tune the Legal-BERT model, and save it to `./lexguard_model/`. Note: A GPU is recommended for faster training.
   ```bash
   python backend/model/train.py
   ```

4. **Start the API Server:**
   ```bash
   uvicorn backend.main:app --reload
   ```

5. **Open the Frontend:**
   Simply open `frontend/index.html` in your web browser. No build step is required!

## API Reference

### `POST /analyze`
Analyzes an uploaded contract file.
- **Body:** `multipart/form-data` with a `contract` field containing the file (.docx, .pdf, .txt, max 10MB).
- **Returns:** JSON containing document risk score, overall risk level, risk summary, and detailed clause breakdown with confidence scores.

### `GET /health`
Checks the health of the API and whether the ML model is loaded into memory.
- **Returns:** `{"status": "ok", "model_loaded": true}`

### `GET /dataset-info`
Provides metadata about the training dataset (CUAD v1).
- **Returns:** JSON metadata including source, number of clauses, and paper reference.

## Credits

**Dataset:**
- **CUAD v1 (Contract Understanding Atticus Dataset):** The Atticus Project, NeurIPS 2021, CC BY 4.0. Contains 13,155 clauses from 509 real contracts.

**Model:**
- **Legal-BERT:** `nlpaueb/legal-bert-base-uncased`, provided by AUEB NLP Group, CC BY 4.0. Pre-trained on 12GB of diverse English legal text.
