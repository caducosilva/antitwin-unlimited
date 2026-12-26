# -*- coding: utf-8 -*-
"""
Registro de execução: mostra na tela e grava um arquivo por computador e por dia.

Cada linha do arquivo é um JSON independente, com data, hora, nível e mensagem.
Autor: Carlos Eduardo | Licença MIT
"""
from __future__ import annotations

import json
import os
import platform
import re
import sys
from datetime import datetime
from pathlib import Path

SUCESSO, ERRO, SEM_DADOS = 0, 1, 2


class Registro:
    def __init__(self, projeto: str, pasta: Path) -> None:
        maquina = re.sub(r"[^A-Z0-9_-]", "", (os.environ.get("COMPUTERNAME") or platform.node()).upper()) or "PC"
        pasta.mkdir(parents=True, exist_ok=True)
        self.projeto = projeto
        self.arquivo = pasta / f"{projeto}_{maquina}_{datetime.now():%Y%m%d}.jsonl"
        self.inicio = datetime.now()
        for saida in (sys.stdout, sys.stderr):
            if hasattr(saida, "reconfigure"):
                saida.reconfigure(encoding="utf-8", errors="replace")
        self._gravar("EXECUCAO_INICIO", " ".join(sys.argv[1:]))

    def _gravar(self, nivel: str, mensagem: str) -> None:
        linha = {"data_hora": f"{datetime.now():%d/%m/%Y %H:%M:%S}", "nivel": nivel, "mensagem": mensagem}
        with self.arquivo.open("a", encoding="utf-8") as saida:
            saida.write(json.dumps(linha, ensure_ascii=False) + "\n")

    def info(self, mensagem: str) -> None:
        print(mensagem, flush=True)
        self._gravar("INFO", mensagem)

    def aviso(self, mensagem: str) -> None:
        print(f"Aviso: {mensagem}", flush=True)
        self._gravar("AVISO", mensagem)

    def erro(self, mensagem: str) -> None:
        print(f"Erro: {mensagem}", file=sys.stderr, flush=True)
        self._gravar("ERRO", mensagem)

    def fim(self, codigo: int) -> int:
        segundos = (datetime.now() - self.inicio).total_seconds()
        self._gravar("EXECUCAO_FIM", f"codigo={codigo} duracao={segundos:.1f}s")
        return codigo
