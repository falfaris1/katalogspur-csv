#!/usr/bin/env python3
"""Check product CSV structure locally. No network calls. Requires Python 3.10+."""
import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

MAX_BYTES = 8_000_000
MAX_ROWS = 25_000
MAX_CELLS = 400_000
MAX_COLUMNS = 400
MAX_ISSUES = 200
SEPARATORS = {'comma': ',', 'semicolon': ';', 'tab': '\t'}
DIALECTS = {
    'shopify': ({'title'}, {'url handle', 'handle'}),
    'woo': ({'id', 'sku', 'artikelnummer', 'gtin, upc, ean, or isbn'},),
}


class InputProblem(Exception):
    """The input cannot be interpreted safely."""


def canonical(value):
    return unicodedata.normalize('NFC', value).strip().casefold()


def detect(text):
    """Compare possible delimiters on the first logical CSV row."""
    choices = []
    for key, delimiter in SEPARATORS.items():
        try:
            row = next(csv.reader(io.StringIO(text, newline=''), delimiter=delimiter, strict=True))
        except (csv.Error, StopIteration):
            continue
        if len(row) > 1:
            choices.append(key)
    if len(choices) != 1:
        raise InputProblem('Use --delimiter comma, semicolon or tab to specify the separator.')
    return choices[0]


def check(raw, profile='generic', delimiter='auto'):
    """Return counts and locations. Never echo cell contents."""
    if len(raw) > MAX_BYTES:
        raise InputProblem('This file exceeds 8 MB.')
    try:
        text = raw.decode('utf-8-sig', 'strict')
    except UnicodeDecodeError as exc:
        raise InputProblem('Expected UTF-8. Re-export the source file as UTF-8.') from exc
    if not text.strip():
        raise InputProblem('No CSV data found.')
    if '\x00' in text or '\ufffd' in text:
        raise InputProblem('Unexpected NUL or replacement character. Check the original encoding.')
    if delimiter == 'auto':
        delimiter = detect(text)
    result = {'profile': profile, 'delimiter': delimiter, 'columns': 0, 'rows': 0,
              'errors': 0, 'warnings': 0, 'issues': [], 'truncated': False}

    def report(level, code, line, column, note):
        result[level + 's'] += 1
        if len(result['issues']) < MAX_ISSUES:
            result['issues'].append({'level': level, 'code': code, 'line': line,
                                     'column': column, 'note': note})
        else:
            result['truncated'] = True

    reader = csv.reader(io.StringIO(text, newline=''), delimiter=SEPARATORS[delimiter], strict=True)
    total_cells = 0
    header = None
    ids = []
    try:
        while True:
            line = reader.line_num + 1
            row = next(reader, None)
            if row is None:
                break
            if not row:
                if header is None:
                    raise InputProblem('The first line must contain column names.')
                report('warning', 'BLANK_LINE', line, 0, 'Empty physical line outside a quoted field.')
                continue
            total_cells += len(row)
            if total_cells > MAX_CELLS or len(row) > MAX_COLUMNS:
                raise InputProblem('Split the file. Limit: 400 columns and 400,000 cells.')
            if header is None:
                header = [canonical(s) for s in row]
                result['columns'] = len(row)
                seen = {}
                for col, value in enumerate(header, 1):
                    if not value:
                        report('error', 'EMPTY_HEADER', 1, col, 'Column has no name.')
                    elif value in seen:
                        report('error', 'DUPLICATE_HEADER', 1, col,
                               f'Same normalized name as column {seen[value]}.')
                    else:
                        seen[value] = col
                    if row[col-1] != row[col-1].strip():
                        report('warning', 'HEADER_SPACE', 1, col, 'Trim outer whitespace.')
                for accepted in DIALECTS.get(profile, ()):
                    if accepted.isdisjoint(header):
                        report('error', 'MISSING_COLUMN', 1, 0,
                               'Expected one of: ' + ' | '.join(sorted(accepted)))
                if profile == 'shopify':
                    if delimiter != 'comma':
                        report('error', 'SHOPIFY_SEPARATOR', 1, 0, 'Export this update as comma-separated CSV.')
                    if 'handle' in header and 'url handle' in header:
                        report('error', 'AMBIGUOUS_HANDLE', 1, 0, 'Keep a single handle column.')
                allowed_ids = (DIALECTS[profile][-1] if profile in DIALECTS else set())
                ids = [i for i, h in enumerate(header) if h in allowed_ids]
                continue
            result['rows'] += 1
            if result['rows'] > MAX_ROWS:
                raise InputProblem('Split the file into parts of at most 25,000 data records.')
            if len(row) != len(header):
                report('error', 'ROW_WIDTH', line, 0, f'Found {len(row)} cells. Expected {len(header)}.')
                continue
            if ids and not any(row[i].strip() for i in ids):
                report('error', 'EMPTY_IDENTIFIER', line, 0, 'No value in mapped identifier columns.')
            for col, value in enumerate(row, 1):
                if re.match(r'^\s*[=+@]', value) or re.match(r'^\s*-[^0-9.,\s]', value):
                    report('warning', 'FORMULA_PREFIX', line, col,
                           'Inspect this prefix before opening the CSV in spreadsheet software.')
                    break
    except csv.Error as exc:
        raise InputProblem(f'CSV syntax at or near physical line {reader.line_num}. Check quoting or field length.') from exc
    if result['rows'] == 0:
        report('error', 'NO_DATA', 1, 0, 'The header has no product records.')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--profile', choices=('generic', *DIALECTS), default='generic')
    parser.add_argument('--delimiter', choices=('auto', *SEPARATORS), default='auto')
    parser.add_argument('--json', action='store_true', help='machine-readable report')
    parser.add_argument('--strict', action='store_true', help='also fail on warnings')
    args = parser.parse_args()
    try:
        if not args.file.is_file():
            raise InputProblem('Expected a regular local file.')
        with args.file.open('rb') as f:
            report = check(f.read(MAX_BYTES + 1), args.profile, args.delimiter)
    except (OSError, InputProblem) as exc:
        msg = str(exc) if isinstance(exc, InputProblem) else 'File could not be read.'
        print(json.dumps({'input_error': msg}) if args.json else msg, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=True))
    else:
        print('{rows} rows, {columns} columns, {errors} errors, {warnings} warnings ({delimiter})'.format(**report))
        for issue in report['issues']:
            print('{level} L{line} C{column} {code} | {note}'.format(**issue))
        if report['truncated']:
            print(f'Only the first {MAX_ISSUES} diagnostics are shown.')
    return int(bool(report['errors'] or (args.strict and report['warnings'])))


if __name__ == '__main__':
    sys.exit(main())
