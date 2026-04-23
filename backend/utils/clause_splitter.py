import re

def split_into_clauses(text: str) -> list[dict]:
    """
    Returns list of:
    {"id": "C1", "heading": "1. INDEMNIFICATION", "text": "full clause text..."}
    
    Detection logic (in order of priority):
    1. Numbered sections: "1.", "2.", "1.1", "1.2.3" followed by uppercase text
    2. SECTION/ARTICLE/CLAUSE keywords followed by number
    3. Lettered subsections: "(a)", "(b)"
    4. Fallback: split on double newlines for paragraphs > 40 characters
    
    Cap each clause at 1500 characters.
    Skip clauses shorter than 40 characters.
    """
    # Normalize newlines
    text = text.replace('\r\n', '\n')
    
    # We will split text primarily by paragraphs (double newlines) and then classify if they contain a heading
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    clauses = []
    current_clause_id = 1
    
    # Regex patterns for detecting clause headings
    # 1. Numbered sections: "1.", "1.1", "1.2.3" potentially followed by uppercase text
    regex_numbered = re.compile(r'^(\d+(?:\.\d+)*\.?)\s+([A-Z0-9\s\.\,\-]+(?:[A-Z]+))')
    
    # 2. SECTION/ARTICLE/CLAUSE keywords followed by number/roman
    regex_keyword = re.compile(r'^(SECTION|ARTICLE|CLAUSE)\s+([A-Z0-9\.]+)(?:\s+(.*))?', re.IGNORECASE)
    
    # 3. Lettered subsections: "(a)", "(b)", "(i)", etc.
    regex_lettered = re.compile(r'^\(([a-zA-Z0-9]{1,3})\)\s+(.*)')
    
    for p in paragraphs:
        if len(p) < 40:
            continue
            
        heading = ""
        # Check patterns
        match_keyword = regex_keyword.search(p)
        if match_keyword:
            kw = match_keyword.group(1).upper()
            num = match_keyword.group(2)
            rest = match_keyword.group(3) or ""
            heading = f"{kw} {num}"
            if rest and len(rest) < 100: # heuristic for heading length
                heading += f" {rest.split('.')[0]}" 
        else:
            match_numbered = regex_numbered.search(p)
            if match_numbered:
                num = match_numbered.group(1)
                title = match_numbered.group(2).strip()
                if len(title) < 100:
                    heading = f"{num} {title}"
            else:
                match_lettered = regex_lettered.search(p)
                if match_lettered:
                    letter = match_lettered.group(1)
                    heading = f"({letter})"
        
        # Fallback heading if none matched
        if not heading:
            # First line up to 50 characters as a fallback heading
            first_line = p.split('\n')[0].strip()
            heading = first_line[:50] + "..." if len(first_line) > 50 else first_line
            
        # Ensure we cap clause text at 1500 chars as requested
        clause_text = p[:1500]
        
        clauses.append({
            "id": f"C{current_clause_id}",
            "heading": heading.strip(),
            "text": clause_text
        })
        current_clause_id += 1
        
    return clauses
