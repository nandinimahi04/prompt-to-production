# skills.md

skills:
  - name: classify_complaint
    description: Classifies a single citizen complaint into a category, priority level, reason, and optional review flag using the fixed UC-0A taxonomy.
    input: A dict with keys complaint_id (string) and description (string) — sourced from one row of the city test CSV.
    output: A dict with keys complaint_id, category (one of 10 allowed strings), priority (Urgent / Standard / Low), reason (one sentence citing words from the description), and flag (NEEDS_REVIEW or empty string).
    error_handling: If the description is missing or empty, return category "Other", priority "Low", reason "No description provided", and flag "NEEDS_REVIEW". If the category cannot be determined confidently, return category "Other" and flag "NEEDS_REVIEW" — never invent a sub-category.

  - name: batch_classify
    description: Reads an input CSV of complaint rows, applies classify_complaint to each row, and writes the classified results to an output CSV.
    input: Two file-path strings — input_path pointing to test_[city].csv (columns: complaint_id, description) and output_path for the results file.
    output: A CSV file at output_path with columns complaint_id, category, priority, reason, flag — one row per input complaint; rows that raise exceptions are written with category "Other", flag "NEEDS_REVIEW", and the error message in reason.
    error_handling: Skips malformed rows without crashing; logs a warning per skipped row; always produces an output file even if every row fails.
