"""Confere o SHA-256 de cada arquivo listado no acervo."""
from hashlib import sha256
from pathlib import Path


root = Path(__file__).resolve().parents[1]
manifest = root / "SHA256SUMS.txt"
errors = []
entries = manifest.read_text(encoding="utf-8").splitlines()
if not entries:
    raise SystemExit("O manifesto está vazio.")
for entry in entries:
    expected, relative_path = entry.split("  ", 1)
    path = root / relative_path
    if not path.is_file():
        errors.append(f"Ausente: {relative_path}")
        continue
    with path.open("rb") as source:
        actual = sha256(source.read()).hexdigest()
    if actual != expected:
        errors.append(f"SHA-256 divergente: {relative_path}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"{len(entries)} arquivos conferidos.")
