from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .utils.file_reader import extract_text
from .utils.clause_splitter import split_into_clauses
from .model.predict import classify_clause, model
import uvicorn

app = FastAPI(title="LexGuard AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    print("LexGuard AI starting. Model loaded state:", model is not None)

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": model is not None}

@app.get("/dataset-info")
def dataset_info():
    return {
        "name": "CUAD v1",
        "source": "dvgodoy/CUAD_v1_Contract_Understanding_clause_classification",
        "clauses": 13155,
        "contracts": 509,
        "label_count": 41,
        "license": "CC BY 4.0",
        "paper": "NeurIPS 2021"
    }

MAX_FILE_SIZE = 10 * 1024 * 1024 # 10 MB

@app.post("/analyze")
async def analyze_contract(contract: UploadFile = File(...)):
    content = await contract.read()
    
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
        
    try:
        text = extract_text(contract.filename, content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting text: {e}")
        
    clauses_raw = split_into_clauses(text)
    
    results_clauses = []
    risk_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    
    for c in clauses_raw:
        pred = classify_clause(c["text"])
        risk_level = pred["risk_level"]
        risk_counts[risk_level] += 1
        
        results_clauses.append({
            "id": c["id"],
            "heading": c["heading"],
            "text": c["text"],
            "risk_level": risk_level,
            "confidence": pred["confidence"],
            "scores": pred["scores"]
        })
        
    # Sort clauses by risk: critical > high > medium > low
    risk_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    results_clauses.sort(key=lambda x: risk_order[x["risk_level"]])
    
    # Document score calculation
    weights = {"critical": 4.0, "high": 2.0, "medium": 1.0, "low": 0.25}
    total_clauses = len(results_clauses)
    
    doc_score = 0
    if total_clauses > 0:
        raw_score = sum(risk_counts[lvl] * weights[lvl] for lvl in risk_counts)
        max_possible_score = total_clauses * weights["critical"]
        doc_score = min(100, int((raw_score / max_possible_score) * 100))
        
    # Overall risk level
    overall_level = "low"
    if doc_score >= 70 or risk_counts["critical"] > 0:
        overall_level = "critical"
    elif doc_score >= 40 or risk_counts["high"] > 0:
        overall_level = "high"
    elif doc_score >= 20:
        overall_level = "medium"
        
    return {
        "filename": contract.filename,
        "word_count": len(text.split()),
        "document_risk_score": doc_score,
        "overall_risk_level": overall_level,
        "risk_summary": risk_counts,
        "clauses": results_clauses
    }

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
