# AntiTwin Unlimited

Motor de busca e remoção de arquivos duplicados de alta performance e sem limite de quantidade.

---

## O problema

1. **O que é:** O **AntiTwin Unlimited** é uma ferramenta de linha de comando e script em Python de alta velocidade para desduplicação de arquivos.
2. **Qual necessidade ataca:** Remove gigabytes de arquivos duplicados acumulados em pastas de mídia ou de recuperação de dados.
3. **Por que existe:** Aplicativos antigos de desduplicação (como o Anti-Twin clássico) possuem travas rígidas de no máximo 1.000 arquivos por execução e travam a memória com pastas gigantes.
4. **Qual o objetivo:** Analisar 100.000+ arquivos em segundos e excluir todas as cópias idênticas de uma só vez sem travas.

---

## Recursos

- ✅ **Sem Limites por Execução:** Analisa e limpa milhares de arquivos em uma única passada.
- ✅ **Precisão 100% Byte a Byte:** Algoritmo em 3 fases (`Tamanho Exato` → `Hash 64KB` → `Hash MD5 Completo`) garantindo 0% de falsos positivos.
- ✅ **Processamento Paralelo Multi-Thread:** Aproveita todos os núcleos do processador para leitura acelerada.
- ✅ **Seleção Inteligente:** Preserva o arquivo original enquanto identifica cópias redundantes numeradas.

---

## Instalação

### Pré-requisitos
- Python 3.8 ou superior

### Instalação
```bash
git clone https://github.com/caducosilva/antitwin-unlimited.git
cd antitwin-unlimited
```

---

## Como usar

### 1. Modo de Prévia (Simulação)
```bash
python main.py "C:\Caminho\Para\Pasta"
```

### 2. Modo de Exclusão Definitiva
```bash
python main.py "C:\Caminho\Para\Pasta" --deletar
```

---

## Configuração

| Parâmetro | Descrição | Padrão |
|---|---|---|
| `target_dir` | Caminho do diretório a ser analisado | Obrigatório |
| `--deletar` | Executa a exclusão física dos arquivos | Desativado (Modo prévia) |

---

## Detalhes técnicos relevantes

- **Benchmark:** Analisou 76.608 arquivos (82.34 GB) e removeu 31.424 duplicados (24.69 GB liberados) em 228 segundos.
- **Falsos Positivos:** 0% (Verificado em lote de testes).

---

## Testes

Para executar o conjunto de testes automatizados:
```bash
python run_test_suite.py
```

---

## Problemas comuns

| Mensagem de erro | Causa provável | Solução |
|---|---|---|
| `O diretório não foi encontrado` | Caminho digitado incorretamente | Verifique as aspas e o caminho completo da pasta |

---

## Apoie o projeto

Se este projeto te ajudou, considere fazer uma doação via PIX:

```
f74458dc-2a36-49bd-9250-1cef4365ebb8
```

---

## Licença

[MIT](LICENSE) — Carlos Eduardo
