# Produkt-CSV im Terminal prüfen

Mit diesem freien Werkzeug kannst du die Struktur einer einzelnen Produktdatei lokal prüfen. Es gibt keine Installation von Zusatzpaketen, keine Netzwerkanfragen und keine Änderungen am Shop.

## Einstieg

Entpacke den Quellcode und öffne das Verzeichnis im Terminal. Du brauchst Python ab Version 3.10. Unter Windows kannst du `py -3` verwenden. Auf macOS und Linux heißt der Befehl häufig `python3`.

```powershell
py -3 catalog_csv.py examples/products.csv --profile shopify
py -3 catalog_csv.py examples/woo.csv --profile woo
py -3 catalog_csv.py examples/update-with-errors.csv --profile shopify --json
```

Im dritten Beispiel hat die zweite Zeile eine Spalte zu viel. Der Produktname mit Komma muss in doppelte Anführungszeichen. In der dritten Zeile fehlt die Kennung. Zeile 1 ist die Kopfzeile. Bei mehrzeiligen Datensätzen meldet das Werkzeug die erste physische Zeile des Datensatzes. Spalte 0 bedeutet, dass die ganze Zeile betroffen ist.

## Grenzen

* Der Standardmodus prüft UTF-8, Feldtrenner, Kopfzeile und Zeilenbreiten. Bei Mehrdeutigkeit nutze `--delimiter comma`, `--delimiter semicolon` oder `--delimiter tab`.
* Die Profile `shopify` und `woo` prüfen zusätzlich auf grundlegende Spalten für Updates. Sie prüfen keine Importberechtigung, Preisänderung oder Verknüpfung im Shop. Die Spaltennamen werden für die Suche vereinheitlicht. Kontrolliere die Originalüberschriften vor dem Import.
* Der Rückgabewert 0 bedeutet keine Fehler in diesen Regeln, 1 bedeutet Befunde und 2 bedeutet Eingabe- oder Lesefehler. Mit `--strict` führen auch Warnungen zum Status 1.
* Das Programm markiert mögliche Formeln in Datenzeilen zur Kontrolle. Es säubert keine Tabellen. Die erste Auffälligkeit dieser Art pro passend breiter Zeile wird gemeldet. Die genauen Grenzen stehen in der [englischen Anleitung](README.md).
* Bewahre Exporte außerhalb öffentlicher Projekte auf. Teile bei Rückfragen nur selbst erstellte Beispiele.

Diese freie Kommandozeilenfassung steht unter der [MIT-Lizenz](LICENSE). Für den Vergleich von Export und Update gibt es getrennte kostenpflichtige Browserwerkzeuge für [Shopify](https://katalogspur.timo1412.chatgpt.site/) und [WooCommerce](https://katalogspur.timo1412.chatgpt.site/woocommerce/).

[Impressum](https://katalogspur.timo1412.chatgpt.site/#impressum) · [Datenschutz](https://katalogspur.timo1412.chatgpt.site/#datenschutz)
