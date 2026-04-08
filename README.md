# Hromadný převod RTF -> PDF

Jednoduchá CLI aplikace v Pythonu pro převod všech `.rtf` souborů ve složce do `.pdf`.

## Požadavky

- Python 3.9+
- LibreOffice (musí být dostupné jako `soffice` v `PATH`)

## Použití

```bash
python3 batch_rtf_to_pdf.py /cesta/ke/slozce
```

### Užitečné volby

- `-r` / `--recursive` – hledat `.rtf` i v podsložkách
- `-o` / `--output-dir` – uložit PDF do jiné složky
- `--overwrite` – přepsat existující PDF

Příklad:

```bash
python3 batch_rtf_to_pdf.py /data/rtf -r -o /data/pdf --overwrite
```
