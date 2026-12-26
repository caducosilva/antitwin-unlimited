# -*- coding: utf-8 -*-
"""
AntiTwin Unlimited: encontra arquivos duplicados e, quando pedido, apaga as cópias.

Uso:
    python scripts/antitwin_unlimited.py <pasta>             só mostra
    python scripts/antitwin_unlimited.py <pasta> --deletar   apaga as cópias

Códigos de saída: 0 encontrou duplicados, 1 erro, 2 nada duplicado.
Autor: Carlos Eduardo | Licença MIT
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import stat
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Callable, Iterable

from registro import ERRO, SEM_DADOS, SUCESSO, Registro

VERSAO = "2.0.0"
BASE_DIR = Path(__file__).resolve().parent.parent
TRABALHADORES = 16
CABECALHO = 64 * 1024
BLOCO = 1024 * 1024
# "foto_1", "foto (2)", "foto - Copia", "foto - Copy (3)"
NOME_DE_COPIA = re.compile(r"(_\d+| \(\d+\)| - (c[oó]pia|copy)( \(\d+\))?)$", re.IGNORECASE)


def resumo_do_arquivo(caminho: Path, limite: int | None = None) -> str | None:
    """Hash do começo do arquivo (com limite) ou do arquivo inteiro. None se não deu para ler."""
    conta = hashlib.blake2b(digest_size=20)
    try:
        with caminho.open("rb") as entrada:
            if limite:
                conta.update(entrada.read(limite))
            else:
                while bloco := entrada.read(BLOCO):
                    conta.update(bloco)
        return conta.hexdigest()
    except OSError:
        return None


def conteudo_igual(a: Path, b: Path) -> bool:
    """Última conferência antes de apagar: compara os dois arquivos byte a byte."""
    with a.open("rb") as x, b.open("rb") as y:
        while True:
            parte_a, parte_b = x.read(BLOCO), y.read(BLOCO)
            if parte_a != parte_b:
                return False
            if not parte_a:
                return True


def escolher_original(grupo: Iterable[Path]) -> Path:
    """Fica o que não tem nome de cópia; no empate, o caminho mais curto e depois o mais antigo."""
    return min(grupo, key=lambda p: (bool(NOME_DE_COPIA.search(p.stem)), len(str(p)), p.stat().st_mtime, str(p)))


def listar_por_tamanho(pasta: Path, log: Registro) -> tuple[dict[int, list[Path]], int, int]:
    """Agrupa por tamanho. Atalhos e arquivos que já dividem o mesmo espaço no disco ficam de fora."""
    grupos: dict[int, list[Path]] = defaultdict(list)
    vistos: set[tuple[int, int]] = set()
    total = ilegiveis = 0
    for raiz, _, nomes in os.walk(pasta):
        for nome in nomes:
            caminho = Path(raiz) / nome
            try:
                dados = caminho.lstat()
            except OSError:
                ilegiveis += 1
                continue
            if not stat.S_ISREG(dados.st_mode) or dados.st_size == 0:
                continue
            if dados.st_nlink > 1:
                identidade = (dados.st_dev, dados.st_ino)
                if identidade in vistos:
                    continue
                vistos.add(identidade)
            total += 1
            grupos[dados.st_size].append(caminho)
    if ilegiveis:
        log.aviso(f"{ilegiveis} arquivo(s) sem permissão de leitura ficaram de fora.")
    return {t: c for t, c in grupos.items() if len(c) > 1}, total, sum(t * len(c) for t, c in grupos.items())


def separar(grupos: Iterable[list[Path]], calcular: Callable[[Path], str | None]) -> list[list[Path]]:
    """Divide cada grupo pelo resultado do cálculo e devolve só o que continua repetido."""
    restantes: list[list[Path]] = []
    with ThreadPoolExecutor(max_workers=TRABALHADORES) as equipe:
        for grupo in grupos:
            partes: dict[str, list[Path]] = defaultdict(list)
            for caminho, valor in zip(grupo, equipe.map(calcular, grupo)):
                if valor:
                    partes[valor].append(caminho)
            restantes += [p for p in partes.values() if len(p) > 1]
    return restantes


def tamanho_legivel(valor: int) -> str:
    return f"{valor / 1024**3:.2f} GB" if valor >= 1024**3 else f"{valor / 1024**2:.2f} MB"


def salvar_relatorio(pares: list[tuple[Path, Path, int]]) -> Path:
    destino = BASE_DIR / "saida" / f"duplicados_{datetime.now():%Y%m%d_%H%M%S}.csv"
    destino.parent.mkdir(exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8-sig") as arquivo:
        tabela = csv.writer(arquivo, delimiter=";")
        tabela.writerow(["ARQUIVO MANTIDO", "ARQUIVO DUPLICADO", "TAMANHO EM BYTES"])
        tabela.writerows(pares)
    return destino


def executar(pasta: Path, deletar: bool, log: Registro) -> int:
    log.info(f"AntiTwin Unlimited {VERSAO}")
    log.info(f"Pasta: {pasta}")
    log.info("Modo: apagar cópias" if deletar else "Modo: simulação, nada será apagado")
    if not pasta.is_dir():
        log.erro(f"A pasta não existe: {pasta}")
        return ERRO

    por_tamanho, total, bytes_total = listar_por_tamanho(pasta, log)
    log.info(f"1 de 3  Tamanho: {total} arquivos, {tamanho_legivel(bytes_total)}, {len(por_tamanho)} grupos iguais")
    por_comeco = separar(por_tamanho.values(), lambda p: resumo_do_arquivo(p, CABECALHO))
    log.info(f"2 de 3  Começo do arquivo: {len(por_comeco)} grupos")
    grupos = separar(por_comeco, resumo_do_arquivo)
    log.info(f"3 de 3  Arquivo inteiro: {len(grupos)} grupos")

    pares: list[tuple[Path, Path, int]] = []
    for grupo in grupos:
        original = escolher_original(grupo)
        pares += [(original, p, p.stat().st_size) for p in grupo if p != original]
    if not pares:
        log.info("Nenhum arquivo duplicado.")
        return SEM_DADOS

    espaco = sum(p[2] for p in pares)
    log.info(f"{len(pares)} cópias ocupam {tamanho_legivel(espaco)}")
    log.info(f"Lista completa: {salvar_relatorio(pares)}")
    if not deletar:
        log.info("Nada foi apagado. Para apagar as cópias, rode de novo com --deletar")
        return SUCESSO

    apagados = liberado = falhas = 0
    for original, copia, tamanho in pares:
        try:
            if not conteudo_igual(original, copia):
                raise OSError("o conteúdo mudou durante a análise, arquivo mantido")
            copia.unlink()
            apagados, liberado = apagados + 1, liberado + tamanho
        except OSError as motivo:
            falhas += 1
            log.aviso(f"Não apagado: {copia} ({motivo})")
    log.info(f"{apagados} cópias apagadas, {tamanho_legivel(liberado)} liberados, {falhas} falhas")
    return ERRO if falhas else SUCESSO


def main() -> int:
    leitor = argparse.ArgumentParser(description="Encontra e apaga arquivos duplicados.")
    leitor.add_argument("pasta", type=Path)
    leitor.add_argument("--deletar", action="store_true", help="apaga as cópias (sem isso, só mostra)")
    opcoes = leitor.parse_args()
    log = Registro("AntiTwin_Unlimited", BASE_DIR / "logs")
    try:
        return log.fim(executar(opcoes.pasta, opcoes.deletar, log))
    except Exception as motivo:  # registra a causa antes de sair
        log.erro(f"{type(motivo).__name__}: {motivo}")
        return log.fim(ERRO)


if __name__ == "__main__":
    sys.exit(main())
