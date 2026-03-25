"""
UC-X — Ask My Documents
A document-constrained policy assistant for HR, IT, and Finance manuals.
"""
import os
import re

# ==========================================
# CONFIGURATION & R.I.C.E. DEFAULTS
# ==========================================
POLICY_DIR = os.path.join("..", "data", "policy-documents")
POLICY_FILES = [
    "policy_hr_leave.txt",
    "policy_it_acceptable_use.txt",
    "policy_finance_reimbursement.txt"
]

REFUSAL_TEMPLATE = (
    "This question is not covered in the available policy documents\n"
    "(policy_hr_leave.txt, policy_it_acceptable_use.txt, policy_finance_reimbursement.txt).\n"
    "Please contact [relevant team] for guidance."
)

STOP_WORDS = {"a", "an", "the", "is", "can", "i", "my", "to", "for", "with", "on", "at", "who", "what", "how", "do", "does", "any", "are"}

# ==========================================
# SKILLS (As defined in skills.md)
# ==========================================

def retrieve_documents():
    """Skill: retrieve_documents"""
    indexed_data = []
    for filename in POLICY_FILES:
        path = os.path.join(POLICY_DIR, filename)
        if not os.path.exists(path):
            base_search = r"D:\Ai workshop\prompt-to-production\data\policy-documents"
            path = os.path.join(base_search, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing required policy file: {filename}")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        # Segment by subsections (e.g., 2.1, 5.2)
        sections = re.split(r'\n(?=\d+\.\d+\s+)', content)
        for sec in sections:
            match = re.match(r'^(\d+\.\d+)\s+([\s\S]+)', sec.strip())
            if match:
                sec_num = match.group(1)
                sec_text = match.group(2).strip()
                indexed_data.append({
                    "doc": filename,
                    "section": sec_num,
                    "original": sec_text.replace('\n', ' '),
                    "searchable": re.sub(r'[^a-zA-Z0-9\s]', '', sec_text).lower() + f" {filename.lower()} section {sec_num}"
                })
    return indexed_data

def answer_question(query, indexed_data):
    """Skill: answer_question"""
    query_clean = re.sub(r'[^a-zA-Z0-9\s]', '', query).lower()
    query_words = [w for w in query_clean.split() if w not in STOP_WORDS]
    if not query_words:
        return REFUSAL_TEMPLATE

    # Keyword Weights for critical distinctions
    WEIGHTS = {
        "personal": 10,
        "corporate": 10,
        "phone": 5,
        "device": 5,
        "leave": 5,
        "unused": 5,
        "reimbursement": 5,
        "receipts": 5,
        "allowance": 5,
        "salary": 5,
        "annual": 3,
        "sick": 3,
        "finance": 3,
        "it": 3,
        "hr": 3
    }

    matches = []
    for entry in indexed_data:
        score = 0
        for word in query_words:
            if word in entry["searchable"]:
                score += WEIGHTS.get(word, 2)
        if score > 0:
            matches.append((score, entry))
            
    if not matches:
        return REFUSAL_TEMPLATE
        
    matches.sort(key=lambda x: x[0], reverse=True)
    top_score, top_match = matches[0]
    
    # RICE Enforcement: Check threshold
    if top_score < 6: # Requires at least one high-weight match or 3 normal ones
        return REFUSAL_TEMPLATE

    # RICE Enforcement: Single Source & Verification
    # Ensure it's not getting confused between docs if there's an ambiguity?
    # Actually, the user rules say never combine. Top match is intrinsically single-source.
    
    return f"{top_match['original']}\n\n(Source: {top_match['doc']}, Section: {top_match['section']})"

# ==========================================
# MAIN EXECUTION
# ==========================================

def main():
    print("UC-X Document Policy Assistant")
    try:
        data = retrieve_documents()
    except Exception as e:
        print(f"Error: {e}")
        return

    while True:
        try:
            query = input("UC-X> ").strip()
            if query.lower() in ["exit", "quit"]: break
            if not query: continue
            print("-" * 40)
            print(answer_question(query, data))
            print("-" * 40 + "\n")
        except EOFError: break
        except KeyboardInterrupt: break

if __name__ == "__main__":
    main()
