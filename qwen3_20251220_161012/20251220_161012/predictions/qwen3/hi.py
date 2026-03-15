import csv
import json
import os
from typing import Any


script_directory = os.path.dirname(os.path.abspath(__file__))


def flatten_json(value: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        flattened: dict[str, Any] = {}
        for key, nested_value in value.items():
            nested_prefix = f"{prefix}.{key}" if prefix else key
            flattened.update(flatten_json(nested_value, nested_prefix))
        return flattened

    if isinstance(value, list):
        flattened = {}
        for index, nested_value in enumerate(value):
            nested_prefix = f"{prefix}[{index}]"
            flattened.update(flatten_json(nested_value, nested_prefix))
        return flattened

    return {prefix: value}


def collect_rows(jsonl_path: str) -> tuple[list[dict[str, Any]], list[str]]:
    rows: list[dict[str, Any]] = []
    fieldnames: list[str] = []
    seen_fields: set[str] = set()

    with open(jsonl_path, "r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {jsonl_path}:{line_number}") from exc

            flattened = flatten_json(record)
            rows.append(flattened)

            for field in flattened:
                if field not in seen_fields:
                    seen_fields.add(field)
                    fieldnames.append(field)

    return rows, fieldnames


def convert_jsonl_to_csv(jsonl_path: str) -> str:
    rows, fieldnames = collect_rows(jsonl_path)
    csv_path = os.path.splitext(jsonl_path)[0] + ".csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    return csv_path


def main() -> None:
    converted_files = 0

    for name in sorted(os.listdir(script_directory)):
        if not name.endswith(".jsonl"):
            continue

        jsonl_path = os.path.join(script_directory, name)
        csv_path = convert_jsonl_to_csv(jsonl_path)
        converted_files += 1
        print(f"Converted {jsonl_path} -> {csv_path}")

    print(f"Finished converting {converted_files} JSONL file(s).")


if __name__ == "__main__":
    main()
