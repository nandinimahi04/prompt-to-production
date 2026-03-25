skills:
  - name: load_dataset
    description: Reads the ward budget CSV, validates columns, and reports null count and location before returning.
    input: File path (string) for ward_budget.csv.
    output: Dataset object containing rows and a report summarizing null count/reasons from the "notes" column.
    error_handling: Refuse if columns (period, ward, category, buffered_amount, actual_spend) are missing.

  - name: compute_growth
    description: Calculates growth (MoM/YoY) for a specific ward and category, returning a per-period table with the formula used.
    input: Ward name (string), Category (string), Growth Type (MoM/YoY string).
    output: Table listing Period, Ward, Category, Actual Spend, Growth Value, and the explicit Formula (e.g., "(Current-Previous)/Previous").
    error_handling: Refuse if ward, category, or growth-type is missing. Report NULL for 2024-03/Ward 2/Drainage etc. as flagged by load_dataset.
