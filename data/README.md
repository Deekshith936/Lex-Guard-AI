# Data Directory

This repository does not include the raw training data to save space.

The primary dataset used for fine-tuning the model is **CUAD v1** (Contract Understanding Atticus Dataset).

## Dataset Source
- **Hugging Face Hub:** `dvgodoy/CUAD_v1_Contract_Understanding_clause_classification`
- **Paper:** NeurIPS 2021
- **License:** CC BY 4.0

The dataset contains 13,155 expert-annotated clauses from 509 real commercial contracts sourced from the SEC EDGAR database.

To load the dataset for training, use the Hugging Face `datasets` library:
```python
from datasets import load_dataset
ds = load_dataset(
    "dvgodoy/CUAD_v1_Contract_Understanding_clause_classification",
    split="train",
    trust_remote_code=True
)
```
