#!/usr/bin/env python3
"""
AntiTwin-Unlimited - Motor de Busca e Remoção de Arquivos Duplicados de Alta Performance
Autor: Carlos Eduardo
Licença: Licença MIT
Copyright (c) 2026 Carlos Eduardo
"""

import os
import sys
import hashlib
import time
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

VERSAO = "1.0.0"

def log(mensagem: str):
    """Exibe mensagens no terminal garantindo o envio imediato dos dados."""
    print(mensagem, flush=True)

def obter_hash_cabecalho(caminho_arquivo: Path) -> str:
    """Lê os primeiros 64KB do arquivo e gera o hash MD5 inicial."""
    try:
        with open(caminho_arquivo, 'rb') as f:
            bloco = f.read(65536)
            return hashlib.md5(bloco).hexdigest()
    except Exception:
        return ""

def obter_hash_completo(caminho_arquivo: Path) -> str:
    """Lê todo o conteúdo do arquivo em blocos de 1MB e gera o hash MD5 definitivo."""
    h = hashlib.md5()
    try:
        with open(caminho_arquivo, 'rb') as f:
            while bloco := f.read(1048576):
                h.update(bloco)
        return h.hexdigest()
    except Exception:
        return ""

def selecionar_arquivo_original(grupo: list) -> Path:
    """
    Seleciona o melhor arquivo original a ser mantido em um grupo de arquivos idênticos.
    Regras de Prioridade:
    1. Dar preferência ao arquivo original em vez de cópias numeradas (ex: 'foto.jpg' em vez de 'foto_1.jpg')
    2. Dar preferência ao caminho de arquivo mais curto
    3. Dar preferência à data de criação/modificação mais antiga
    """
    def chave_ordenacao(p: Path):
        nome_sem_ext = p.stem
        tem_sufixo_numerico = 1 if '_' in nome_sem_ext and nome_sem_ext.split('_')[-1].isdigit() else 0
        return (tem_sufixo_numerico, len(str(p)), p.stat().st_mtime)

    grupo_ordenado = sorted(grupo, key=chave_ordenacao)
    return grupo_ordenado[0]

def desduplicar_diretorio(diretorio_alvo: Path, apenas_simulacao: bool = True, max_trabalhadores: int = 16):
    """Executa a desduplicação em 3 fases no diretório especificado."""
    log("=" * 67)
    log(f"  AntiTwin Unlimited v{VERSAO} - Remoção Otimizada de Duplicados")
    log(f"  Autor: Carlos Eduardo")
    log(f"  Pasta Alvo: {diretorio_alvo}")
    log(f"  Modo: {'APENAS SIMULAÇÃO (Modo de Prévia)' if apenas_simulacao else 'EXCLUSÃO DEFINITIVA DE DUPLICADOS'}")
    log("=" * 67)

    if not diretorio_alvo.exists():
        log(f"Erro: O diretório '{diretorio_alvo}' não foi encontrado!")
        return

    tempo_inicio = time.time()
    
    # Fase 1: Agrupamento por Tamanho Exato
    log("\n[Fase 1] Indexando tamanhos de arquivos...")
    grupos_por_tamanho = defaultdict(list)
    total_arquivos = 0
    total_bytes = 0

    for raiz, diretarios, arquivos in os.walk(diretorio_alvo):
        for arq in arquivos:
            p = Path(raiz) / arq
            try:
                tam = p.stat().st_size
                if tam > 0:
                    grupos_por_tamanho[tam].append(p)
                    total_arquivos += 1
                    total_bytes += tam
            except Exception:
                pass

    log(f"Mapeados {total_arquivos} arquivos no total ({total_bytes / (1024**3):.2f} GB).")
    potenciais_duplicados = {tam: caminhos for tam, caminhos in grupos_por_tamanho.items() if len(caminhos) > 1}
    total_candidatos = sum(len(caminhos) for caminhos in potenciais_duplicados.values())
    log(f"Encontrados {total_candidatos} arquivos candidatos divididos em {len(potenciais_duplicados)} grupos de tamanho.")

    if not potenciais_duplicados:
        log("Nenhum arquivo duplicado encontrado!")
        return

    # Fase 2: Hash do Cabeçalho (64KB em Paralelo)
    log("\n[Fase 2] Calculando hashes dos primeiros 64KB (Processamento Paralelo)...")
    candidatos_cabecalho = []
    for tam, caminhos in potenciais_duplicados.items():
        for p in caminhos:
            candidatos_cabecalho.append((p, tam))

    grupos_cabecalho = defaultdict(list)
    def verificar_cabecalho(item):
        p, tam = item
        hh = obter_hash_cabecalho(p)
        return (tam, hh), p

    with ThreadPoolExecutor(max_workers=max_trabalhadores) as executor:
        resultados = executor.map(verificar_cabecalho, candidatos_cabecalho)
        for chave, p in resultados:
            if chave[1]:
                grupos_cabecalho[chave].append(p)

    potenciais_completos = {k: caminhos for k, caminhos in grupos_cabecalho.items() if len(caminhos) > 1}
    total_candidatos_completos = sum(len(caminhos) for caminhos in potenciais_completos.values())
    log(f"Filtrado para {total_candidatos_completos} arquivos que coincidem no cabeçalho.")

    # Fase 3: Hash Completo MD5 (Paralelo)
    log("\n[Fase 3] Calculando hashes completos dos arquivos (Processamento Paralelo)...")
    candidatos_completos = []
    for chave, caminhos in potenciais_completos.items():
        for p in caminhos:
            candidatos_completos.append(p)

    def verificar_completo(p):
        fh = obter_hash_completo(p)
        return fh, p

    grupos_finais = defaultdict(list)
    with ThreadPoolExecutor(max_workers=max_trabalhadores) as executor:
        resultados = executor.map(verificar_completo, candidatos_completos)
        for fh, p in resultados:
            if fh:
                grupos_finais[fh].append(p)

    grupos_duplicados = [caminhos for caminhos in grupos_finais.values() if len(caminhos) > 1]
    
    arquivos_para_deletar = []
    bytes_para_liberar = 0

    for grupo in grupos_duplicados:
        arquivo_manter = selecionar_arquivo_original(grupo)
        for p in grupo:
            if p != arquivo_manter:
                arquivos_para_deletar.append(p)
                bytes_para_liberar += p.stat().st_size

    tempo_decorrido = time.time() - tempo_inicio

    log("\n" + "=" * 67)
    log("  RESUMO DOS RESULTADOS")
    log("=" * 67)
    log(f"  - Total de Arquivos Analisados: {total_arquivos}")
    log(f"  - Grupos de Duplicados Identificados: {len(grupos_duplicados)}")
    log(f"  - Arquivos Duplicados para Remover: {len(arquivos_para_deletar)}")
    log(f"  - Espaço a ser Recuperado: {bytes_para_liberar / (1024**3):.2f} GB ({bytes_para_liberar / (1024**2):.2f} MB)")
    log(f"  - Tempo Total de Processamento: {tempo_decorrido:.2f} segundos")
    log("=" * 67)

    if not arquivos_para_deletar:
        log("Nenhum arquivo duplicado para deletar.")
        return

    if apenas_simulacao:
        log("\n[MODO DE PRÉVIA] Nenhum arquivo foi deletado.")
        log("Passe a opção --deletar para executar a exclusão real.")
    else:
        log(f"\nExcluindo {len(arquivos_para_deletar)} arquivos duplicados...")
        deletados_com_sucesso = 0
        falhas = 0
        for p in arquivos_para_deletar:
            try:
                p.unlink()
                deletados_com_sucesso += 1
            except Exception as e:
                falhas += 1
                log(f"Falha ao deletar {p}: {e}")
        log(f"\nExclusão concluída! {deletados_com_sucesso} arquivos deletados com sucesso ({bytes_para_liberar / (1024**3):.2f} GB liberados).")

def main():
    if len(sys.argv) < 2:
        log("Uso: python main.py <diretorio_alvo> [--deletar]")
        log("Exemplo: python main.py C:\\Users\\abobi\\Videos\\recu_organizado --deletar")
        sys.exit(1)

    alvo = Path(sys.argv[1])
    executar_deletacao = "--deletar" in sys.argv or "--delete" in sys.argv
    desduplicar_diretorio(alvo, apenas_simulacao=not executar_deletacao)

if __name__ == "__main__":
    main()
