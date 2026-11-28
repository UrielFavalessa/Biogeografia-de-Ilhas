# Apresentação — Ecologia de Comunidades, Biogeografia de Ilhas e Conservação

Apresentação de 19 slides (16:9) construída a partir do **Roteiro de Seminário**, seguindo o guia de design *Ilhas Oceânicas & Dinâmica Insular*.

## Como apresentar

```bash
# opção 1 — abrir direto no navegador (funciona offline)
xdg-open index.html

# opção 2 — servidor local (se preferir URL)
npx serve .
```

| Tecla                     | Ação                                 |
| ------------------------- | -------------------------------------- |
| `→` `↓` `Espaço` | próximo slide                         |
| `←` `↑`             | slide anterior                         |
| `Esc`                   | visão geral (todos os slides)         |
| `F`                     | tela cheia                             |
| `B`                     | tela preta                             |
| barra inferior            | barra de progresso da sessão (30 min) |

## Estrutura

```
slides/
├── index.html            ← apresentação final (gerada)
├── index.template.html   ← edite o TEXTO dos slides aqui
├── build.py              ← regenera os gráficos SVG + index.html
├── theme.css             ← paleta, tipografia e layout
├── fonts.css             ← Montserrat + Inter locais (offline)
├── fonts/                ← woff2 das fontes
├── vendor/               ← reveal.js 5.1 (local)
├── assets/               ← 7 fotos (Wikimedia) + 7 gráficos SVG
├── biogeografia_de_ilhas.pptx ← exportação dos 19 slides atuais
├── docs/
│   ├── biogeografia_de_ilhas.pdf ← exportação em PDF dos 19 slides
│   └── deck.pptx         ← versão anterior de 10 slides, com texto editável
├── gerar_pptx.py         ← regenera docs/deck.pptx
├── rasterizar_graficos.py← SVG → PNG @2x para a versão editável
├── verificar_pptx.py     ← valida a versão editável
└── CREDITS.md            ← autor, licença e fonte de cada imagem
```

### Editar o conteúdo

1. Texto dos slides → `index.template.html`
2. Regenerar → `python3 build.py`
3. Atualizar navegador (`F5`)

As cores estão em `theme.css` (`--azul`, `--turquesa`, `--coral`, `--mata`, `--papel`).

### Editar um gráfico

Os gráficos nascem do `build.py` (curvas calculadas) e são gravados em `assets/*.svg`.
Para mudar curvas, números ou rótulos, altere a função correspondente em `build.py`
e rode `python3 build.py`. Para ajustes pontuais de estilo, edite o `.svg` em `assets/`
— mas note que o `build.py` sobrescreve esses arquivos.

## Exportações da apresentação atual

Os 19 slides do HTML estão disponíveis em [PowerPoint](biogeografia_de_ilhas.pptx)
e [PDF](docs/biogeografia_de_ilhas.pdf). A exportação PowerPoint incorpora cada
slide como uma imagem em alta resolução.

## Versão editável anterior

O arquivo [docs/deck.pptx](docs/deck.pptx) contém 10 slides em formato 16:9, com
títulos, tópicos e nomes editáveis. Gráficos e fotos entram como imagem.

```bash
python3 -m venv /tmp/venv-pptx && /tmp/venv-pptx/bin/pip install python-pptx
/tmp/venv-pptx/bin/python gerar_pptx.py      # gera docs/deck.pptx
/tmp/venv-pptx/bin/python verificar_pptx.py  # limites, texto, palavras-chave
```

- Se um **gráfico** mudar no `build.py`, rode antes `rasterizar_graficos.py`
  (converte os SVG em PNG @2x — precisa do Firefox headless).
- O conteúdo dessa versão é definido em `gerar_pptx.py`.
- **Fontes:** o arquivo declara Montserrat + Inter. Se a máquina não as tiver,
  o PowerPoint substitui (Arial/Calibri) e o texto pode quebrar em linha
  diferente — o `verificar_pptx.py` já avalia isso com margem.

## Conteúdo da versão editável anterior

| #  | Slide                                                       | Bloco       |
| -- | ----------------------------------------------------------- | ----------- |
| 1  | Capa (fundo `#0A2540`)                                    | —          |
| 2  | Ilha oceânica × ilha de habitat + pergunta-guia           | 1 · 00–05 |
| 3  | Analogia da festa → I, E, S*, T*                           | 2 · 05–12 |
| 4  | Modelo de equilíbrio dinâmico + relação espécie–área | 2 · 05–12 |
| 5  | Defaunação por fumigação (esquema do método)           | 3 · 12–18 |
| 6  | Recolonização e turnover (250–730 dias)                  | 3 · 12–18 |
| 7  | Matriz permeável + fusão-fissão glacial                  | 4 · 18–24 |
| 8  | Biogeografia funcional + Antropoceno                        | 4 · 18–24 |
| 9  | Seis pilares da conservação                               | 5 · 24–30 |
| 10 | Síntese + referências (fundo `#0A2540`)                 | 5 · 24–30 |

## Observações acadêmicas

- Os gráficos são **redesenhos esquemáticos** na paleta do guia — não digitalizações das
  figuras originais (direitos reservados). As formas seguem a descrição do Roteiro e das
  publicações citadas; valores numéricos são ilustrativos.
- Nenhuma data ou horário é exibido; sem brasão institucional.
- Créditos completos das fotos em `CREDITS.md`.
