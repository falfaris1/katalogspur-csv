# Katalogspur CSV

Find the first broken row in a product CSV before starting an import. Check one file offline in a desktop browser or in a Python script. Useful for people who receive catalog updates from suppliers.

[Anleitung auf Deutsch](DE.md) · [MIT license](LICENSE)

## Open in a browser

[Download the standalone HTML file](https://github.com/falfaris1/katalogspur-csv/releases/latest/download/katalogspur-csv.html) and open the saved copy in a current desktop browser. Choose **Load example** or select the Shopify or WooCommerce profile and open your own CSV. Switch between English and German at any time.

File contents stay in the browser. The checker has no upload function and needs no account. Select **Reset** to clear the current record set. Double quotes occurring in a field must be escaped inside a quoted field. If automatic detection fails, select your delimiter.

## Run in a terminal

Requires Python 3.10 or later. No third-party packages.

Download the source, open a terminal in this directory and run one of these commands. On Windows, replace `python3` with `py -3` if needed.

```sh
python3 catalog_csv.py examples/products.csv --profile shopify
python3 catalog_csv.py examples/woo.csv --profile woo --json
python3 catalog_csv.py examples/update-with-errors.csv --profile shopify
```

The third command exits with status 1. A comma in the first product name splits a row, and the next product has an empty handle.

```text
2 rows, 4 columns, 2 errors, 0 warnings (comma)
error L2 C0 ROW_WIDTH | Found 5 cells. Expected 4.
error L3 C0 EMPTY_IDENTIFIER | No value in mapped identifier columns.
```

Put double quotes around the product name that contains a comma. Restore the missing identifier from the source system. Re-run the command on a copy of the corrected file.

## What the profiles check

| Profile | Intended input | Additional checks |
| --- | --- | --- |
| `generic` | CSV or TSV with a header | Non-empty, unique header names and consistent record widths |
| `shopify` | Existing product updates | Comma separator, Title, URL handle or Handle, an identifier on every data record |
| `woo` | Existing product updates | At least one of ID, SKU, Artikelnummer or the global identifier field and a non-empty identifier on each record |

Profiles are deliberately small. They check column presence and structure. They cannot establish that an identifier belongs to the intended product, compare against an older export, or certify an import. WooCommerce support for global identifiers depends on version and field mapping.

## Use in a local pipeline

* Choose `--delimiter comma`, `--delimiter semicolon` or `--delimiter tab` to override automatic detection. Quote embedded separators. The default may reject ambiguous headers. UTF-8 with or without a BOM is accepted.
* Use `--json` for machine-readable diagnostics. A line is the physical start of a CSV record, counting from one. Column zero refers to the entire record. The report omits cell contents. Input errors go to standard error.
* Status 0 means no errors under these checks. Status 1 means findings, including warnings when `--strict` is active. Status 2 indicates a file, parsing, limit or argument error.
* Formula-like prefixes can trigger a warning. A warning is a prompt for review. The scanner flags at most one such prefix per well-sized data row and is not a spreadsheet sanitizer.
* Limits are 8,000,000 bytes, 25,000 data records, 400 columns and 400,000 cells. The Python CSV parser also enforces its own field size limit. The HTML version uses stricter quote placement and lowercases header names. The CLI uses Python case folding. A malformed record or a Unicode header can produce different diagnostics. Reports include up to 200 detailed findings and an overall count.
* Files are read locally. The script makes no network requests and never writes to the input. Keep customer data and shop exports out of public issues.

See the official [Shopify CSV reference](https://help.shopify.com/en/manual/products/import-export/using-csv) and [WooCommerce CSV guide](https://woocommerce.com/document/product-csv-importer-exporter/) before importing.

## Related desktop tools

The same project offers separate paid, offline tools for German businesses that compare two files and report price drops and changed identifiers. Details and sample reports are available for [Shopify](https://katalogspur.timo1412.chatgpt.site/) and [WooCommerce](https://katalogspur.timo1412.chatgpt.site/woocommerce/). The CLI works independently. Katalogspur is unaffiliated with either platform.

[Provider information](https://katalogspur.timo1412.chatgpt.site/#impressum) · [Privacy](https://katalogspur.timo1412.chatgpt.site/#datenschutz)
