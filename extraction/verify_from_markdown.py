"""Reconstruct ordinary provisions and compare all nominal incidences with data/edges.csv."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

from legal_text import edges_for, labels, restore, segments


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    root = Path(__file__).resolve().parents[1]
    register = read_csv(root / "data/source_register.csv")
    laws = {r["id"]: int(r["ordinary_articles"]) for r in read_csv(root / "data/instruments.csv")}
    versions = {r["id"]: r["sha256_md"] for r in read_csv(root / "data/versions.csv")}
    expected = {}
    for r in read_csv(root / "data/edges.csv"):
        key = (r["source"], r["article"], r["target"])
        expected[key] = tuple(int(r[k]) for k in ("mentions", "has_locator", "official_title", "first_page"))
    title_catalogue = [{"id": r["catalogue_id"], "titulo": r["title"], "registro_catalogo": r["catalogue_entry"]}
                       for r in register]
    trie, _ = labels(title_catalogue)
    measured = {}
    provisions = Counter()
    visited = set()
    for path in sorted((root / "boveda/2026-12-15").glob("*.md")):
        identifier = path.name.split("_", 1)[0]
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != versions[identifier]:
            raise ValueError(f"Source checksum mismatch in {path.name}")
        visited.add(identifier)
        if identifier not in laws:
            continue
        articles, _, _ = segments(restore(raw.decode("utf-8-sig")), False, identifier)
        provisions[identifier] = len(articles)
        for article in articles:
            for match in edges_for(article, trie):
                target = match["ley_destino"]
                if match["decision"] != "aceptada" or target not in laws:
                    continue
                key = (identifier, article["articulo"], target)
                record = measured.setdefault(key, [0, 0, 0, int(match["pagina"])])
                record[0] += 1
                record[1] += bool(match["localizador_destino"])
                record[2] += match["forma"] == "título oficial"
    if visited != set(versions) or dict(provisions) != laws:
        raise ValueError("Source inventory or per-instrument ordinary article counts differ")
    actual = {key: tuple(v) for key, v in measured.items()}
    if actual != expected:
        different = sorted(key for key in expected.keys() | actual.keys() if expected.get(key) != actual.get(key))
        raise ValueError(f"{len(different)} incidence records differ. First five keys: {different[:5]}")
    print(f"{len(visited)} Markdown hashes, {sum(provisions.values())} ordinary articles, "
          f"{len(actual)} article-target pairs and {sum(v[0] for v in actual.values())} mentions verified.")


if __name__ == "__main__":
    main()
