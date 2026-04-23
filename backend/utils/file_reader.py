import io
import fitz  # pymupdf
import docx

def extract_text(filename: str, file_bytes: bytes) -> str:
    """
    Supports: .docx (python-docx), .pdf (pymupdf/fitz), .txt (utf-8 with latin-1 fallback)
    Raises ValueError for unsupported extensions.
    """
    ext = filename.lower().split('.')[-1]
    
    if ext == 'docx':
        doc = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)
        
    elif ext == 'pdf':
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text_pages = []
        for page in doc:
            text = page.get_text()
            if text.strip():
                text_pages.append(text)
        return "\n\n".join(text_pages)
        
    elif ext == 'txt':
        try:
            return file_bytes.decode('utf-8')
        except UnicodeDecodeError:
            return file_bytes.decode('latin-1')
            
    else:
        raise ValueError(f"Unsupported file extension: .{ext}. Supported formats are .docx, .pdf, .txt")
