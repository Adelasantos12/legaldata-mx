"""Recuperar las fuentes del manifiesto y comprobar su identidad antes de usarlas."""
import csv
import hashlib
import shutil
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parents[1]
PDF = BASE / "fuentes" / "pdf"
TXT = BASE / "fuentes" / "textos_pdf"

def sha256(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def acquire(record):
    ident = record["id"]
    pdf = PDF / (ident + ".pdf")
    text = TXT / (ident + ".txt")
    if pdf.exists() and sha256(pdf) != record["sha256_pdf"]:
        raise ValueError(f"El PDF local difiere del manifiesto: {ident}")
    if text.exists() and sha256(text) != record["sha256_txt"]:
        raise ValueError(f"El texto local difiere del manifiesto: {ident}")
    with tempfile.TemporaryDirectory(dir=PDF.parent) as temp:
        scratch = Path(temp)
        if not pdf.exists():
            request = Request(record["url"], headers={"User-Agent": "NormTrace-corpus-verification"})
            tmp_pdf = scratch / "fuente.pdf"
            with urlopen(request, timeout=45) as source, tmp_pdf.open("wb") as destination:
                shutil.copyfileobj(source, destination)
            if sha256(tmp_pdf) != record["sha256_pdf"]:
                raise ValueError(f"La versión que sirve la URL difiere del corte: {ident}")
            tmp_pdf.replace(pdf)
        if not text.exists():
            tmp_text = scratch / "texto.txt"
            subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(pdf), str(tmp_text)], check=True)
            if sha256(tmp_text) != record["sha256_txt"]:
                raise ValueError(f"La extracción de texto difiere del manifiesto: {ident}")
            tmp_text.replace(text)
    return text

def main():
    PDF.mkdir(parents=True, exist_ok=True)
    TXT.mkdir(parents=True, exist_ok=True)
    (BASE / "auditoria").mkdir(exist_ok=True)
    with (BASE / "datos" / "huellas_fuentes.csv").open(encoding="utf-8-sig", newline="") as source:
        records = list(csv.DictReader(source))
    with ThreadPoolExecutor(max_workers=4) as pool:
        texts = list(pool.map(acquire, records))
    path = BASE / "datos" / "textos_oficiales.zip"
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        tmp_zip = Path(temp) / "textos.zip"
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for file in sorted(texts):
                bundle.write(file, file.relative_to(BASE))
        tmp_zip.replace(path)
    print(f"Fuentes y textos verificados: {len(texts)}")

if __name__ == "__main__":
    main()

