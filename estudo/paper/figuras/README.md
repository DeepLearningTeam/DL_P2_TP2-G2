# Figuras do relatório

Cada script gera uma figura a partir das execuções guardadas, sem correr modelos. Executar na raiz do projeto, com o `matplotlib` 3.11.2 instalado.

| Comando | Figura | Precisa de |
|---|---|---|
| `python -m estudo.paper.figuras.fig1` | Pipeline do assistente | Nada |
| `python -m estudo.paper.figuras.fig2` | Respostas sem RAG e com RAG, lado a lado | `texto-final` e anotação |
| `python -m estudo.paper.figuras.fig3` | Recusa em função do limiar e fidelidade por subgrupo | `texto-final`; a fidelidade exige também a anotação |
| `python -m estudo.paper.figuras.fig4` | Podridão-negra: fotografia, Grad-CAM e leitura do VLM | `visao-final-teste` e `visao-final-holdout` |
| `python -m estudo.paper.figuras.fig6` | Calibração da CNN e do VLM | `visao-final-teste` e `visao-final-holdout` |

A fidelidade da figura 3 só considera as perguntas respondíveis, como previsto no [protocolo](../../../PROTOCOLO.md). A da tabela 2 inclui também as respostas dadas a perguntas sem resposta nos documentos, pelo que os totais podem diferir.

No Windows, usar `.\.venv\Scripts\python.exe` em vez de `python`. A figura 5 é a captura anotada da aplicação, feita à mão.

As figuras ficam em `saida/`, em PNG (300 dpi) e PDF. As figuras 3, 4 e 6 incluem um CSV com os valores desenhados.

Para um ensaio com outra execução, indicar `--texto` ou `--imagem` e uma pasta em `--destino`. Os scripts não gravam em `saida/` figuras com dados de validação.
