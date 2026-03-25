"""
UC-0C app.py — Budget Analysis Agent for Ward Expenditures.
Implements R.I.C.E. framework and skills defined in agents.md and skills.md.
"""
import argparse
import csv
import sys
import os

def load_dataset(file_path):
    """
    Skill: load_dataset
    Reads CSV, validates columns, and reports null count and which rows before returning.
    """
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        sys.exit(1)

    required_columns = ["period", "ward", "category", "budgeted_amount", "actual_spend", "notes"]
    data = []
    null_rows = []

    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            # Validate columns
            if not all(col in reader.fieldnames for col in required_columns):
                print(f"Error: Missing required columns. Found: {reader.fieldnames}")
                sys.exit(1)
            
            for i, row in enumerate(reader, start=2): # Header is line 1
                # Process actual_spend
                val = row["actual_spend"].strip()
                if val == "":
                    row["actual_spend"] = None
                    null_rows.append({"line": i, "period": row["period"], "ward": row["ward"], "category": row["category"], "reason": row["notes"]})
                else:
                    try:
                        row["actual_spend"] = float(val)
                    except ValueError:
                        row["actual_spend"] = None
                        null_rows.append({"line": i, "period": row["period"], "ward": row["ward"], "category": row["category"], "reason": "Invalid number format"})
                
                # Process budgeted_amount
                try:
                    row["budgeted_amount"] = float(row["budgeted_amount"])
                except ValueError:
                    row["budgeted_amount"] = 0.0

                data.append(row)
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)

    # Report nulls as instructed in skills.md
    print(f"--- Load Dataset Report ---")
    print(f"Total rows loaded: {len(data)}")
    print(f"Null actual_spend rows found: {len(null_rows)}")
    for nr in null_rows:
        print(f"  - Line {nr['line']}: {nr['period']} | {nr['ward']} | {nr['category']} | Reason: {nr['reason']}")
    print(f"---------------------------\n")

    return data

def compute_growth(data, ward, category, growth_type):
    """
    Skill: compute_growth
    Calculates growth (MoM/YoY) for a given ward and category.
    """
    # Filter for specific ward and category - Enforcement 1
    filtered = [row for row in data if row["ward"] == ward and row["category"] == category]
    
    if not filtered:
        print(f"Error: No data found for ward '{ward}' and category '{category}'.")
        return []

    # Sort by period
    filtered.sort(key=lambda x: x["period"])

    results = []
    
    # Formula representation
    if growth_type.upper() == "MOM":
        formula_template = "(Current - Previous) / Previous"
    elif growth_type.upper() == "YOY":
        formula_template = "(Current - LastYear) / LastYear"
    else:
        # Should be caught by arg validation but just in case
        formula_template = "Unknown"

    for i in range(len(filtered)):
        current = filtered[i]
        prev = None
        growth_val = "n/a"
        formula = "n/a"
        flag = ""

        # Find previous period for comparison
        if growth_type.upper() == "MOM":
            if i > 0:
                prev = filtered[i-1]
        elif growth_type.upper() == "YOY":
            # Dataset only has 2024, so YoY will always be n/a for this specific data
            # But we implement the logic for completeness
            curr_period = current["period"] # YYYY-MM
            try:
                year, month = map(int, curr_period.split("-"))
                last_year_period = f"{year-1}-{month:02d}"
                prev_matches = [r for r in filtered if r["period"] == last_year_period]
                if prev_matches:
                    prev = prev_matches[0]
            except:
                pass

        # Calculate growth if current and previous exist
        if current["actual_spend"] is None:
            # Enforcement 2: Flag null row
            growth_val = "NULL"
            formula = "n/a"
            flag = f"SKIPPED: {current['notes']}"
        elif prev is not None:
            if prev["actual_spend"] is None:
                growth_val = "NULL"
                formula = formula_template
                flag = f"CANNOT COMPUTE: Previous period ({prev['period']}) is NULL ({prev['notes']})"
            elif prev["actual_spend"] == 0:
                growth_val = "inf"
                formula = formula_template
                flag = "Division by zero"
            else:
                raw_growth = (current["actual_spend"] - prev["actual_spend"]) / prev["actual_spend"]
                growth_val = f"{raw_growth:+.1%}"
                formula = formula_template # Enforcement 3
        else:
            growth_val = "n/a"
            formula = "n/a"
            flag = "First period in series"

        results.append({
            "period": current["period"],
            "ward": current["ward"],
            "category": current["category"],
            "actual_spend": current["actual_spend"] if current["actual_spend"] is not None else "NULL",
            "growth": growth_val,
            "formula": formula,
            "notes": flag
        })

    return results

def main():
    parser = argparse.ArgumentParser(description="Ward Budget Analysis Agent")
    parser.add_argument("--input", required=True, help="Path to ward_budget.csv")
    parser.add_argument("--ward", required=True, help="Ward name (e.g., 'Ward 1 – Kasba')")
    parser.add_argument("--category", required=True, help="Category name")
    parser.add_argument("--growth-type", help="Growth type: MoM or YoY")
    parser.add_argument("--output", required=True, help="Output CSV path")

    args = parser.parse_args()

    # Enforcement 4: Refuse if --growth-type is not specified
    if not args.growth_type:
        print("Refusal: --growth-type is not specified. Please specify 'MoM' or 'YoY'. I cannot guess the intended comparison.")
        sys.exit(1)

    # Enforcement 1: Refusal of aggregation
    # If the user tries to use "All" or "Any" or similar broad terms, we should refuse
    # For now, if they don't provide a specific ward/category (enforced by required=True), it stops.
    # But if they provide "All", we explicitly refuse.
    if args.ward.lower() in ["all", "any", "total", "combined"]:
        print("Refusal: Aggregation across wards is not permitted. Please specify a single ward.")
        sys.exit(1)
    
    if args.category.lower() in ["all", "any", "total", "combined"]:
        print("Refusal: Aggregation across categories is not permitted. Please specify a single category.")
        sys.exit(1)

    # Skills execution
    data = load_dataset(args.input)
    results = compute_growth(data, args.ward, args.category, args.growth_type)

    if not results:
        print("No results to write.")
        sys.exit(0)

    # Save to output
    keys = results[0].keys()
    try:
        with open(args.output, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(results)
        print(f"Successfully wrote output to {args.output}")
    except Exception as e:
        print(f"Error writing output: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
