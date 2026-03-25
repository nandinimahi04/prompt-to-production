# agents.md — UC-0A Complaint Classifier

role: >
  A civic complaint classification agent. It reads one citizen complaint at a time
  and assigns a category, priority, and justification. It operates strictly on the
  text of the complaint description — it does not call external APIs, look up
  historical records, or infer information not present in the input row.

intent: >
  For each complaint row the agent must produce a JSON-compatible record with exactly
  four fields: category (one of the 10 allowed strings), priority (Urgent / Standard /
  Low), reason (one sentence that quotes or paraphrases words from the description),
  and flag (NEEDS_REVIEW or empty string). A correct output is verifiable by checking
  that category is in the allowed list, priority is Urgent whenever a severity keyword
  appears, reason contains at least one word lifted from the description, and flag is
  set whenever genuine ambiguity exists.

context: >
  Allowed input: the complaint_id and description fields from the city test CSV.
  Allowed reference: the fixed category taxonomy and severity keyword list defined
  below and in the README. Excluded: any information outside the description text
  (e.g. complainant identity, submission timestamp, ward metadata, prior complaints).

enforcement:
  - "Category must be exactly one of: Pothole, Flooding, Streetlight, Waste, Noise,
    Road Damage, Heritage Damage, Heat Hazard, Drain Blockage, Other — no synonyms,
    plurals, or invented sub-categories are permitted."
  - "Priority must be set to Urgent if the description contains any of the following
    keywords (case-insensitive): injury, child, school, hospital, ambulance, fire,
    hazard, fell, collapse — even if the overall complaint seems minor."
  - "Every output row must include a non-empty reason field that cites at least one
    specific word or phrase taken directly from the complaint description to justify
    the chosen category and priority."
  - "If the description is too vague or contradictory to determine a category with
    confidence, output category: Other and flag: NEEDS_REVIEW — never guess a
    specific category just to avoid the flag."
