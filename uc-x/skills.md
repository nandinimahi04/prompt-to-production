skills:
  - name: retrieve_documents
    description: Loads and indexes all policy files from provided paths, mapping content by document name and section number.
    input: List of paths to policy_hr_leave.txt, policy_it_acceptable_use.txt, and policy_finance_reimbursement.txt.
    output: Indexed collection of document content for fast retrieval.
    error_handling: Stop process and report error if any policy file is missing or unreadable.

  - name: answer_question
    description: Searches the indexed documents for an answer; provides single-source response + citation OR returns the refusal template.
    input: User inquiry (string) and the indexed documents structure.
    output: Valid answer with citation OR the verbatim refusal template.
    error_handling: Return refusal template if answer requires blending documents or isn't present.
