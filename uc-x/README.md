# UC-X — Ask My Documents

**What it does:** Answers staff questions strictly from three policy documents.

**Failure modes taught:**

- **Cross-document blending** — AI merges two policies into an answer neither supports
- **Hedged hallucination** — AI says "while not explicitly covered..." instead of refusing
- **Condition dropping** — multi-condition answers lose one condition

**Input files:**

```
data/policy-documents/policy_hr_leave.txt
data/policy-documents/policy_it_acceptable_use.txt
data/policy-documents/policy_finance_reimbursement.txt
```

**Run command:**

```bash
cd uc-x
python3 app.py
```
