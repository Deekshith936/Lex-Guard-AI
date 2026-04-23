import os
import json
import torch
import numpy as np
from datasets import load_dataset, Dataset
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    TrainingArguments, 
    Trainer,
    EarlyStoppingCallback
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
import pandas as pd
from risk_mapping import CUAD_RISK_MAP, DEFAULT_RISK

def get_risk(label_name: str) -> str:
    return CUAD_RISK_MAP.get(label_name, DEFAULT_RISK)

def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    
    acc = accuracy_score(labels, preds)
    f1_macro = f1_score(labels, preds, average='macro')
    f1_weighted = f1_score(labels, preds, average='weighted')
    
    return {
        'accuracy': acc,
        'f1_macro': f1_macro,
        'f1_weighted': f1_weighted
    }

def main():
    print("Loading dataset...")
    ds = load_dataset(
        "dvgodoy/CUAD_v1_Contract_Understanding_clause_classification",
        split="train",
        trust_remote_code=True
    )
    df = ds.to_pandas()
    
    print("Applying risk mapping...")
    df['risk_label'] = df['label'].apply(get_risk)
    
    label2id = {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}
    id2label = {0: 'low', 1: 'medium', 2: 'high', 3: 'critical'}
    
    df['label_id'] = df['risk_label'].map(label2id)
    
    texts = df['clause'].tolist()
    labels = df['label_id'].tolist()
    
    print("Splitting dataset 70/15/15...")
    train_texts, temp_texts, train_labels, temp_labels = train_test_split(
        texts, labels, test_size=0.3, stratify=labels, random_state=42
    )
    val_texts, test_texts, val_labels, test_labels = train_test_split(
        temp_texts, temp_labels, test_size=0.5, stratify=temp_labels, random_state=42
    )
    
    model_name = "nlpaueb/legal-bert-base-uncased"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    print("Tokenizing datasets...")
    def tokenize(texts, labels):
        encodings = tokenizer(texts, truncation=True, padding='max_length', max_length=256)
        dataset = Dataset.from_dict({
            'input_ids': encodings['input_ids'],
            'attention_mask': encodings['attention_mask'],
            'labels': labels
        })
        return dataset
        
    train_dataset = tokenize(train_texts, train_labels)
    val_dataset = tokenize(val_texts, val_labels)
    test_dataset = tokenize(test_texts, test_labels)
    
    print("Loading model...")
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=4,
        id2label=id2label,
        label2id=label2id
    )
    
    training_args = TrainingArguments(
        output_dir='./results',
        num_train_epochs=4,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        learning_rate=2e-5,
        warmup_ratio=0.1,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1_macro",
        fp16=torch.cuda.is_available(),
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=2)]
    )
    
    print("Starting training...")
    trainer.train()
    
    print("Saving model to ./lexguard_model/...")
    model.save_pretrained("./lexguard_model/")
    tokenizer.save_pretrained("./lexguard_model/")
    
    print("Evaluating on test set...")
    predictions = trainer.predict(test_dataset)
    preds = predictions.predictions.argmax(-1)
    
    metrics = compute_metrics(predictions)
    
    report = classification_report(test_labels, preds, target_names=['low', 'medium', 'high', 'critical'], output_dict=True)
    conf_matrix = confusion_matrix(test_labels, preds).tolist()
    
    eval_results = {
        "accuracy": metrics['accuracy'],
        "f1_macro": metrics['f1_macro'],
        "f1_weighted": metrics['f1_weighted'],
        "per_class_report": report,
        "confusion_matrix": conf_matrix
    }
    
    with open("./eval_results.json", "w") as f:
        json.dump(eval_results, f, indent=4)
        
    print("Training complete. Results saved to eval_results.json")

if __name__ == "__main__":
    main()
