#!/usr/bin/env python3
"""Jednoduchá CLI aplikace pro hromadný převod .rtf souborů na .pdf."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Hromadný převod .rtf souborů na .pdf přes LibreOffice."
    )
    parser.add_argument(
        "input_dir",
        type=Path,
        help="Složka, ve které se hledají .rtf soubory.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=None,
        help="Výstupní složka pro PDF (default: stejná jako input).",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Prohledávat podsložky rekurzivně.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Přepsat existující PDF soubory.",
    )
    return parser.parse_args()


def ensure_libreoffice() -> str:
    soffice = shutil.which("soffice")
    if not soffice:
        print(
            "Chyba: LibreOffice (soffice) není v PATH. Nainstalujte LibreOffice.",
            file=sys.stderr,
        )
        sys.exit(2)
    return soffice


def find_rtf_files(input_dir: Path, recursive: bool) -> list[Path]:
    pattern = "**/*.rtf" if recursive else "*.rtf"
    files = sorted(input_dir.glob(pattern))
    return [f for f in files if f.is_file()]


def convert_one(soffice: str, source: Path, out_dir: Path) -> tuple[bool, str]:
    cmd = [
        soffice,
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(out_dir),
        str(source),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        details = result.stderr.strip() or result.stdout.strip() or "Neznámá chyba"
        return False, details

    return True, "OK"


def main() -> int:
    args = parse_args()
    input_dir = args.input_dir.resolve()

    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Chyba: vstupní složka neexistuje nebo není složka: {input_dir}", file=sys.stderr)
        return 1

    output_root = (args.output_dir or input_dir).resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    soffice = ensure_libreoffice()
    rtf_files = find_rtf_files(input_dir, args.recursive)

    if not rtf_files:
        print("Nebyly nalezeny žádné .rtf soubory.")
        return 0

    converted = 0
    skipped = 0
    failed = 0

    for src in rtf_files:
        if args.output_dir:
            rel_parent = src.parent.relative_to(input_dir)
            out_dir = output_root / rel_parent
            out_dir.mkdir(parents=True, exist_ok=True)
        else:
            out_dir = src.parent

        target_pdf = out_dir / f"{src.stem}.pdf"

        if target_pdf.exists() and not args.overwrite:
            print(f"Přeskakuji (už existuje): {target_pdf}")
            skipped += 1
            continue

        ok, message = convert_one(soffice, src, out_dir)
        if ok:
            print(f"Hotovo: {src} -> {target_pdf}")
            converted += 1
        else:
            print(f"Chyba při převodu {src}: {message}", file=sys.stderr)
            failed += 1

    print("\nSouhrn:")
    print(f"  Převedeno: {converted}")
    print(f"  Přeskočeno: {skipped}")
    print(f"  Chyby: {failed}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
