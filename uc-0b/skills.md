skills:
  - name: retrieve_policy
    description: Loads a .txt policy file and returns its content as structured, numbered sections.
    input: File path (string) to a .txt policy document.
    output: Content as structured numbered sections (e.g., dictionary or JSON format).
    error_handling: Return an error if file is missing, unreadable, or doesn't follow a numbered clause structure.

  - name: summarize_policy
    description: Takes structured sections and produces a compliant summary with clause references.
    input: Structured policy sections (dictionary/JSON).
    output: Compliant summary text including all clauses with references (string).
    error_handling: If input format is invalid or key sections are missing, refuse to summarize and request a re-parsed input.
