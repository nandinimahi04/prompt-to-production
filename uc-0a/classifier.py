"""
UC-0A — Complaint Classifier
Deterministic rule-based implementation matching arshdeep's screen.
Zero-dependency and API-free for local workshop execution.
"""
import argparse
import csv
import os

# --- TAXONOMY MAPPING ---
ALLOWED_CATEGORIES = [
    "Pothole", "Flooding", "Streetlight", "Waste", "Noise",
    "Road Damage", "Heritage Damage", "Heat Hazard", "Drain Blockage", "Other"
]

TAXONOMY_KEYWORDS = {
    "Pothole": ["pothole", "pit", "hole in road"],
    "Flooding": ["flood", "waterlog", "submerge", "rain water", "tank overflow"],
    "Streetlight": ["light", "lamp", "pole", "darkness", "bulb", "glow", "st.light"],
    "Waste": ["garbage", "trash", "waste", "dump", "smell", "stink", "litter", "dead animal"],
    "Noise": ["noise", "loud", "sound", "music", "construction", "horn"],
    "Road Damage": ["crack", "road broken", "asphalt", "tile", "footpath", "sidewalk"],
    "Heritage Damage": ["monument", "statue", "heritage", "historic", "temple", "museum", "clock tower"],
    "Heat Hazard": ["heat", "hot", "sunstroke", "summer", "sun"],
    "Drain Blockage": ["drain", "sewage", "gutter", "clog", "stuck", "choked"],
}

URGENT_KEYWORDS = [
    "injury", "child", "school", "hospital", "ambulance", 
    "fire", "hazard", "fell", "collapse"
]

def classify_complaint(row: dict) -> dict:
    complaint_id = str(row.get("complaint_id", "UNKNOWN")).strip()
    description = str(row.get("description", "")).strip()
    desc_lower = description.lower()

    if not description or desc_lower in ["nan", "null"]:
        return {
            "complaint_id": complaint_id, "category": "Other", "priority": "Low",
            "reason": "No description provided", "flag": "NEEDS_REVIEW"
        }

    category = "Other"
    found_cat = None
    for cat, kws in TAXONOMY_KEYWORDS.items():
        if any(k in desc_lower for k in kws):
            category = cat
            found_cat = cat
            break
            
    flag = "" if found_cat else "NEEDS_REVIEW"
    priority = "Standard"
    if any(k in desc_lower for k in URGENT_KEYWORDS):
        priority = "Urgent"

    matched = []
    if found_cat: matched += [k for k in TAXONOMY_KEYWORDS[found_cat] if k in desc_lower]
    matched += [k for k in URGENT_KEYWORDS if k in desc_lower]
    
    reason = f"Identified as {category} due to '{matched[0]}' in description." if matched else "Classified based on general context."

    return {"complaint_id": complaint_id, "category": category, "priority": priority, "reason": reason, "flag": flag}

def batch_classify(input_path: str, output_path: str):
    fields = ['complaint_id', 'category', 'priority', 'reason', 'flag']
    if not os.path.exists(input_path): return
    with open(input_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        with open(output_path, mode='w', encoding='utf-8', newline='') as out:
            writer = csv.DictWriter(out, fieldnames=fields)
            writer.writeheader()
            for row in reader:
                if any(row.values()): writer.writerow(classify_complaint(row))
    print(f"Done. Results written to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    batch_classify(args.input, args.output)
