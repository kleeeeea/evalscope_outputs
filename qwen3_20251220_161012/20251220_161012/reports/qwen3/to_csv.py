import csv
import json
import os


script_directory = os.path.dirname(os.path.abspath(__file__))


def join_name(value):
    if isinstance(value, list):
        return "/".join(str(item) for item in value)
    return value


def build_rows(report):
    base_row = {
        "name": report.get("name"),
        "dataset_name": report.get("dataset_name"),
        "dataset_pretty_name": report.get("dataset_pretty_name"),
        "dataset_description": report.get("dataset_description"),
        "model_name": report.get("model_name"),
        "overall_score": report.get("score"),
        "analysis": report.get("analysis"),
    }

    rows = []
    for metric in report.get("metrics", []):
        metric_row = {
            **base_row,
            "metric_name": metric.get("name"),
            "metric_num": metric.get("num"),
            "metric_score": metric.get("score"),
            "metric_macro_score": metric.get("macro_score"),
        }

        categories = metric.get("categories") or []
        if not categories:
            rows.append(metric_row)
            continue

        for category in categories:
            category_row = {
                **metric_row,
                "category_name": join_name(category.get("name")),
                "category_num": category.get("num"),
                "category_score": category.get("score"),
                "category_macro_score": category.get("macro_score"),
            }

            subsets = category.get("subsets") or []
            if not subsets:
                rows.append(category_row)
                continue

            for subset in subsets:
                rows.append(
                    {
                        **category_row,
                        "subset_name": subset.get("name"),
                        "subset_num": subset.get("num"),
                        "subset_score": subset.get("score"),
                    }
                )

    if not rows:
        rows.append(base_row)
    return rows


def collect_rows(directory):
    rows = []
    for filename in sorted(os.listdir(directory)):
        if not filename.endswith(".json"):
            continue

        file_path = os.path.join(directory, filename)
        with open(file_path, "r", encoding="utf-8") as file:
            report = json.load(file)

        for row in build_rows(report):
            row["source_file"] = filename
            rows.append(row)
    return rows


def write_csv(rows, output_path):
    fieldnames = sorted({key for row in rows for key in row.keys()})
    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    rows = collect_rows(script_directory)
    output_path = os.path.join(script_directory, "summary.csv")
    write_csv(rows, output_path)
    print(f"Wrote {len(rows)} rows to {output_path}")


if __name__ == "__main__":
    main()
