"""Recupera ou verifica aquisições da ANM documentadas na pesquisa."""

from argparse import ArgumentParser
import csv
from datetime import UTC, datetime
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen

FONTES = {
    "sigmine": (
        "https://dadosabertos.anm.gov.br/SIGMINE/PROCESSOS_MINERARIOS/BRASIL.zip",
        "SIGMINE_BRASIL.zip",
        "c7254e850e3f9def9b9198a9814b6de2dfd590518773346b594ccd84799364cb",
    ),
    "cfem": (
        "https://dadosabertos.anm.gov.br/CFEM/CFEM_Arrecadacao_2022_2026.csv",
        "CFEM_Arrecadacao_2022_2026.csv",
        "8afc9d9370d01bd270cd0fcb988157be382dc09795fa5f9d9083d8d92c1db2f7",
    ),
}


def verificar(fonte, arquivo):
    with arquivo.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    print(f"{arquivo.name}: {arquivo.stat().st_size} bytes; SHA-256 {sha}")
    if sha != FONTES[fonte][2]:
        raise ValueError("O arquivo difere do retrato utilizado no artigo.")


def baixar(fonte, destino, aceitar_atualizacao):
    url, nome, esperado = FONTES[fonte]
    destino.mkdir(parents=True, exist_ok=True)
    arquivo = destino / nome
    registro = arquivo.with_suffix(arquivo.suffix + ".manifesto.csv")
    if arquivo.exists() or registro.exists():
        raise FileExistsError(f"Escolha um diretório novo. O destino já existe: {arquivo}")
    sha = hashlib.sha256()
    total = 0
    consulta = Request(url, headers={"User-Agent": "Acervo-reprodutivel-Parana/1.0"})

    with TemporaryDirectory(prefix="coleta_", dir=destino) as area:
        download = Path(area) / nome
        documento = Path(area) / registro.name
        with urlopen(consulta, timeout=120) as resposta, download.open("xb") as out:
            if "html" in resposta.headers.get("Content-Type", "").casefold():
                raise ValueError("A fonte retornou uma página HTML em vez do arquivo solicitado.")
            for bloco in iter(lambda: resposta.read(1024 * 1024), b""):
                total += len(bloco)
                sha.update(bloco)
                out.write(bloco)
        hash_real = sha.hexdigest()
        if not total:
            raise ValueError("A fonte retornou arquivo vazio.")
        coincide = hash_real == esperado
        if not coincide and not aceitar_atualizacao:
            raise ValueError("A fonte dinâmica devolveu outro retrato. Use a cópia histórica ou aceite a atualização.")
        with documento.open("x", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fonte", "url", "coleta_utc", "bytes", "sha256", "sha256_2026_08_21", "coincide"])
            writer.writerow([fonte, url, datetime.now(UTC).isoformat(), total, hash_real, esperado, coincide])
        download.rename(arquivo)
        documento.rename(registro)
    print(f"{arquivo.name}: {total} bytes; SHA-256 {hash_real}")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("fonte", choices=FONTES)
    modo = cli.add_mutually_exclusive_group(required=True)
    modo.add_argument("--saida", type=Path, help="Pasta para um novo download.")
    modo.add_argument("--verificar", type=Path, help="Arquivo local para conferir o retrato de 21/08/2026.")
    cli.add_argument("--aceitar-atualizacao", action="store_true", help="Aceita versão diferente do retrato de 2026.")
    args = cli.parse_args()
    if args.verificar:
        verificar(args.fonte, args.verificar)
    else:
        baixar(args.fonte, args.saida, args.aceitar_atualizacao)


if __name__ == "__main__":
    main()
