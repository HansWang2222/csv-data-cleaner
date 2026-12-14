# CSV Data Cleaner

A small command-line tool that cleans a messy CSV file and reports what it changed.
Built as a learning/portfolio project with AI assistance; the code uses only the
Python standard library.

## What it does

- Trims whitespace in headers and cells
- Normalises headers to `snake_case` (`Customer Name` → `customer_name`)
- Makes repeated header names unique (`price`, `price_2`)
- Drops fully empty rows and exact duplicate rows
- Prints a JSON quality report (rows in/out, duplicates removed, missing cells)

## Usage

```bash
python3 clean_csv.py sample_messy_sales.csv cleaned.csv --report report.json
```

Options:

- `--keep-duplicates` — keep exact duplicate rows
- `--report report.json` — also save the quality report to a file

## Example report

```json
{
  "input_rows": 6,
  "output_rows": 4,
  "empty_rows_removed": 1,
  "duplicate_rows_removed": 1,
  "missing_cells_in_output": 1,
  "columns": ["customer_name", "city", "product", "price_pln", "order_date"]
}
```

## Tests

```bash
python3 -m unittest -v
```

## 中文说明

一个用 Python 标准库写的小工具：清理格式混乱的 CSV（去空格、统一表头、
删空行和重复行），并输出一份 JSON 数据质量报告。适合数据整理类兼职的演示作品。
