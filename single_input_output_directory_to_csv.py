import csv
import json
import os


jsonl_reviews_parent_directory = '/Users/l/klee_code/p0/wangshengyao_evalscope/evalscope/data/output/qwen3_20251220_161012/20251220_161012/reviews'

import os

script_directory = os.path.join(f"{os.path.dirname(os.path.abspath(__file__))}", '')

def flatten_record(data, prefix="", flattened=None):
    if flattened is None:
        flattened = {}

    if isinstance(data, dict):
        for key, value in data.items():
            next_prefix = f"{prefix}.{key}" if prefix else key
            flatten_record(value, next_prefix, flattened)
        return flattened

    if isinstance(data, list):
        flattened[prefix] = json.dumps(data, ensure_ascii=False)
        return flattened

    flattened[prefix] = data
    return flattened


def load_jsonl_rows(path):
    rows = []
    fieldnames = []
    seen_fields = set()

    with open(path, "r", encoding="utf-8") as jsonl_file:
        for line_number, line in enumerate(jsonl_file, start=1):
            stripped = line.strip()
            if not stripped:
                continue

            record = json.loads(stripped)
            flattened = flatten_record(record)
            rows.append(flattened)

            for field in flattened:
                if field not in seen_fields:
                    seen_fields.add(field)
                    fieldnames.append(field)

    return fieldnames, rows


def convert_jsonl_to_csv(jsonl_path):
    csv_path = os.path.splitext(jsonl_path)[0] + ".csv"
    fieldnames, rows = load_jsonl_rows(jsonl_path)

    if not rows:
        print(f"skip empty file: {jsonl_path}")
        return

    with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    print(f"converted: {jsonl_path} -> {csv_path}")


def iter_jsonl_files(root_directory):
    for current_root, _, filenames in os.walk(root_directory):
        for filename in sorted(filenames):
            if filename.endswith(".jsonl"):
                yield os.path.join(current_root, filename)


def main():
    for jsonl_path in iter_jsonl_files(jsonl_reviews_parent_directory):
        convert_jsonl_to_csv(jsonl_path)


if __name__ == "__main__":
    main()
