import re

ISLAMABAD_SECTORS = ["G-10", "G-11", "F-7", "F-8", "I-8", "I-9", "H-8", "H-9", "E-7", "D-12", "Blue Area", "Faizabad", "Rawalpindi"]

def extract_location_from_text(text: str) -> str:
    """Return first matching sector name found in text, else Islamabad or Unknown sector."""
    if not text:
        return "Unknown sector"
    text_upper = text.upper()
    
    # 1. First scan for specific sector names (except general Rawalpindi which we map to sector)
    for sector in ISLAMABAD_SECTORS:
        if sector == "Rawalpindi":
            continue
        pattern = r'\b' + re.escape(sector.upper()) + r'\b'
        if re.search(pattern, text_upper):
            return sector
            
    # 2. If general city name found, return a default "Islamabad"
    if "ISLAMABAD" in text_upper or "RAWALPINDI" in text_upper:
        return "Islamabad"
        
    return "Unknown sector"
