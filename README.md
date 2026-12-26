![AntiTwin Unlimited](documentacao/imagens/capa.png)

# AntiTwin Unlimited

Encontra arquivos duplicados em pastas de qualquer tamanho. Primeiro mostra; só apaga quando você confirma, e confere cada cópia byte a byte antes.

| | |
| :-- | :-- |
| Linguagem | Python 3.10 ou mais novo, sem instalar mais nada |
| Sistema | Windows, Linux e macOS |
| Entrega | Lista em CSV com o arquivo mantido e a cópia |
| Licença | [MIT](LICENSE) |

## Por que existe

O Anti-Twin clássico processa 1.000 arquivos por vez. Em uma recuperação de disco com 76.608 arquivos (82,34 GB), seriam 32 rodadas à mão. A primeira versão deste programa fez em uma: 31.424 cópias, 24,69 GB liberados.

## Usar

No Windows, dê dois cliques em `AntiTwin_Unlimited.bat` ou arraste a pasta para cima dele. Pelo terminal:

```bash
git clone https://github.com/caducosilva/antitwin-unlimited.git
cd antitwin-unlimited
python scripts/antitwin_unlimited.py "D:\Fotos"             # só mostra
python scripts/antitwin_unlimited.py "D:\Fotos" --deletar   # apaga as cópias
```

> A exclusão é definitiva, não passa pela Lixeira. Rode sem `--deletar` primeiro e confira o CSV em `saida/`.

## Como funciona

```text
 TODOS OS ARQUIVOS
        |
        v
 1. mesmo tamanho?            descarta a maioria sem abrir nada
        |
        v
 2. mesmo começo (64 KB)?     leitura rápida, em paralelo
        |
        v
 3. mesmo conteúdo inteiro?   hash do arquivo todo
        |
        v
 lista em CSV  ---- sem --deletar, termina aqui
        |
        v
 4. compara byte a byte com o que fica  --->  apaga a cópia
```

## Regras

| Nº | Regra |
| :-: | :-- |
| R01 | Sem `--deletar`, nada é apagado |
| R02 | Fica o arquivo sem nome de cópia (`foto.jpg` em vez de `foto_1.jpg`, `foto (2).jpg` ou `foto - Copia.jpg`) |
| R03 | No empate, fica o de caminho mais curto e depois o mais antigo |
| R04 | Atalhos simbólicos são ignorados, para nunca apagar o arquivo de verdade |
| R05 | Arquivos que já dividem o mesmo espaço no disco (links físicos) não contam como cópia |
| R06 | Arquivos vazios são ignorados |
| R07 | Se o conteúdo mudou durante a análise, o arquivo é mantido |

## Códigos de saída

| Código | Significa |
| :-: | :-- |
| `0` | Encontrou duplicados (e apagou, se foi pedido) |
| `1` | Erro, ou alguma cópia não pôde ser apagada |
| `2` | Nenhum duplicado |

Cada execução fica registrada em `logs/`, um arquivo por computador e por dia.

## Estrutura

```text
antitwin-unlimited/
  AntiTwin_Unlimited.bat           atalho para o Windows
  scripts/antitwin_unlimited.py    o programa
  scripts/registro.py              log
  testes/                          8 testes com arquivos reais
```

Para testar: `python -m unittest discover testes`

## Histórico

| Versão | Data | Mudança |
| :-- | :-- | :-- |
| 2.0.0 | 26/12/2026 | Corrige a perda de arquivo quando havia atalho simbólico na pasta. Conferência byte a byte antes de apagar, lista em CSV, log, códigos de saída e testes. O programa mudou de `main.py` para `scripts/antitwin_unlimited.py` |
| 1.0.0 | 11/08/2026 | Primeira versão |

## Apoie

Se ajudou, um Pix é bem-vindo: `f74458dc-2a36-49bd-9250-1cef4365ebb8`

Feito por [Carlos Eduardo](https://github.com/caducosilva), sob licença [MIT](LICENSE).
