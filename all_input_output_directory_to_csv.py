import csv
import json
import os
from collections import defaultdict

output_root_directory = os.path.dirname(os.path.abspath(__file__))
merged_csv_output_directory = os.path.join(output_root_directory, "merged_reviews_csv")

# Process every reviews/*.jsonl file under the output directory and merge rows from
# different models into one CSV when they share the same dataset filename.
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


def extract_metadata(jsonl_path):
    relative_path = os.path.relpath(jsonl_path, output_root_directory)
    path_parts = relative_path.split(os.sep)
    reviews_index = path_parts.index("reviews")

    run_root = path_parts[0]
    run_timestamp = path_parts[1] if len(path_parts) > 1 else ""
    model_name = path_parts[reviews_index + 1] if len(path_parts) > reviews_index + 1 else ""
    dataset_filename = os.path.basename(jsonl_path)

    return {
        "source_jsonl_path": jsonl_path,
        "run_root": run_root,
        "run_timestamp": run_timestamp,
        "model_name": model_name,
        "dataset_filename": dataset_filename,
    }


def collect_dataset_rows(root_directory):
    dataset_rows = defaultdict(list)
    dataset_fieldnames = defaultdict(list)
    dataset_seen_fields = defaultdict(set)

    for jsonl_path in iter_review_jsonl_files(root_directory):
        metadata = extract_metadata(jsonl_path)
        fieldnames, rows = load_jsonl_rows(jsonl_path)
        dataset_filename = metadata["dataset_filename"]

        if not rows:
            print(f"skip empty file: {jsonl_path}")
            continue

        metadata_fields = list(metadata.keys())
        for field in metadata_fields + fieldnames:
            if field not in dataset_seen_fields[dataset_filename]:
                dataset_seen_fields[dataset_filename].add(field)
                dataset_fieldnames[dataset_filename].append(field)

        for row in rows:
            merged_row = dict(metadata)
            merged_row.update(row)
            dataset_rows[dataset_filename].append(merged_row)

    return dataset_fieldnames, dataset_rows


def write_merged_csvs(dataset_fieldnames, dataset_rows, destination_directory):
    os.makedirs(destination_directory, exist_ok=True)

    for dataset_filename in sorted(dataset_rows):
        rows = dataset_rows[dataset_filename]
        csv_filename = os.path.splitext(dataset_filename)[0] + ".csv"
        csv_path = os.path.join(destination_directory, csv_filename)

        with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=dataset_fieldnames[dataset_filename])
            writer.writeheader()
            for row in rows:
                writer.writerow(row)

        print(f"merged: {len(rows)} rows -> {csv_path}")


def iter_review_jsonl_files(root_directory):
    for current_root, _, filenames in os.walk(root_directory):
        for filename in sorted(filenames):
            if filename.endswith(".jsonl") and f"{os.sep}reviews{os.sep}" in os.path.join(current_root, filename):
                yield os.path.join(current_root, filename)


def main():
    dataset_fieldnames, dataset_rows = collect_dataset_rows(output_root_directory)

    if not dataset_rows:
        print(f"no review jsonl files found under: {output_root_directory}")
        return

    write_merged_csvs(dataset_fieldnames, dataset_rows, merged_csv_output_directory)


if __name__ == "__main__":
    main()
