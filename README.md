# AntiTwin Unlimited 🚀

![Licença: MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-yellow.svg)
![Versão Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Plataforma](https://img.shields.io/badge/plataforma-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)

> **Motor de Busca e Remoção de Arquivos Duplicados de Alta Performance (Sem Limites)**  
> *Autor: Carlos Eduardo*

---

## 📌 Visão Geral

O **AntiTwin Unlimited** é uma ferramenta moderna, ultra-rápida e multi-thread desenvolvida para superar as limitações dos softwares antigos de desduplicação de arquivos.

Ao contrário de softwares legados (como o Anti-Twin clássico), que possuem uma limitação rígida de processar no máximo 1.000 arquivos por vez e travam em grandes volumes de dados, o **AntiTwin Unlimited** é capaz de analisar **100.000+ arquivos e centenas de gigabytes em uma única execução**, com 0% de limitação em lote e 100% de precisão byte a byte.

---

## ✨ Funcionalidades

- ⚡ **Sem Limites de Arquivos:** Analise e limpe 10.000, 50.000 ou 100.000+ arquivos de uma só vez.
- 🎯 **Verificação 100% Exata Byte a Byte:** Utiliza um pipeline de filtragem em 3 fases (`Tamanho Exato` → `Hash do Cabeçalho 64KB` → `Hash Completo MD5`) garantindo **0% de falsos positivos**.
- 🚀 **Processamento Paralelo Multi-Thread:** Aproveita todos os núcleos do processador e a velocidade de SSDs NVMe para ler centenas de arquivos por segundo.
- 🛡️ **Seleção Inteligente do Arquivo Original:** Preserva automaticamente o arquivo original (ex: `foto.jpg`) enquanto identifica e marca apenas as cópias repetidas/numeradas (ex: `foto_1.jpg`, `foto_2.jpg`) para exclusão.
- 🔍 **Modo de Prévia (Simulação Segura):** Permite inspecionar o número de duplicados e o total de gigabytes que serão liberados antes de realizar qualquer exclusão.
- 💻 **Leve e Multi-Plataforma:** Sem dependências externas complexas (utiliza bibliotecas nativas do Python).

---

## ⚡ Fluxo de Processamento em 3 Fases

```
  [ Todos os Arquivos ]
           │
           ▼
   Fase 1: Agrupamento por Tamanho Exato em Bytes (Descarta ~95% dos arquivos únicos instantaneamente)
           │
           ▼
   Fase 2: Hash do Cabeçalho de 64KB em Paralelo (Filtra arquivos de mesmo tamanho que possuem conteúdos diferentes)
           │
           ▼
   Fase 3: Hash Completo MD5 (Garante a correspondência byte a byte dos grupos duplicados)
           │
           ▼
  [ Remoção dos Duplicados Redundantes & Recuperação de Espaço em Disco ]
```

---

## 🚀 Teste Real de Desempenho (Benchmark)

Testado em uma estrutura real de recuperação com **76.608 arquivos (82,34 GB)**:

| Métrica | Anti-Twin Antigo | AntiTwin Unlimited |
| :--- | :---: | :---: |
| **Limite Máximo por Execução** | 1.000 arquivos / vez | **ILIMITADO** |
| **Arquivos Analisados** | 76.608 arquivos | **76.608 arquivos** |
| **Duplicados Eliminados** | 1.000 (Exigia 32 execuções manuais) | **31.424 arquivos eliminados de 1ª vez** |
| **Espaço Liberado** | ~0,8 GB por vez | **24,69 GB Liberados Instantaneamente** |
| **Falsos Positivos** | Risco de travamento por RAM | **0% (100% Verificado)** |

---

## 📦 Instalação

Não é necessária nenhuma instalação complexa:

```bash
git clone https://github.com/caducosilva/antitwin-unlimited.git
cd antitwin-unlimited
```

---

## 💻 Como Usar

### 1. Modo de Prévia (Simulação Segura)
Analisa a pasta informada e gera o relatório do total de duplicados e espaço a ser liberado **sem apagar nenhum arquivo**:

```bash
python main.py "C:\Caminho\Para\Sua\Pasta"
```

### 2. Modo de Exclusão (Execução Ilimitada)
Analisa e apaga **todos os arquivos duplicados de uma só vez**:

```bash
python main.py "C:\Caminho\Para\Sua\Pasta" --deletar
```

### 3. Lançador de 1-Clique para Windows
Dê dois cliques no arquivo `AntiTwin_Unlimited.bat`, cole ou arraste a pasta desejada para a janela e escolha a opção desejada!

---

## 📜 Licença

Distribuído sob a **Licença MIT**. Veja o arquivo [`LICENSE`](LICENSE) para mais detalhes.

Copyright (c) 2026 **Carlos Eduardo**
