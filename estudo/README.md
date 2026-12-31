# Estudo do Assistente da Vinha

Esta pasta contém a avaliação do assistente: os dados, os programas que a executam e os resultados do relatório. O que se mede e porquê está no [protocolo](../PROTOCOLO.md). Aqui está como executar.

## 1. Visão geral

A avaliação tem quatro passos:

```text
correr os modelos  →  anotar as respostas  →  resumir em tabelas  →  desenhar as figuras
   execucoes/          paper/fidelidade/       paper/tabelas/        paper/figuras/saida/
```

Só o primeiro passo usa os modelos. A anotação é feita por duas pessoas e pode demorar várias horas a cada uma; em alternativa, pode ser feita por uma IA ([secção 6.3](#63-anotação-por-ia)). Os passos seguintes leem o que ficou guardado e podem ser repetidos.

| Avaliação | O que compara | Secção |
|---|---|---|
| Texto | Respostas sem RAG, com RAG sem corte e com RAG com corte | [5](#5-avaliação-final) |
| Recuperação | Presença da fonte certa entre as cinco passagens | [5](#5-avaliação-final) |
| Imagem | Classificação das folhas pela CNN e pelo VLM | [5](#5-avaliação-final) |
| Quatro modos com fotografia | Respostas à mesma fotografia e pergunta | [6.1](#61-quatro-modos-com-a-mesma-fotografia) |
| Conversas com fotografia | Identificação e pergunta de seguimento | [6.2](#62-conversas-com-fotografia) |

**Comandos.** Executar na raiz do repositório, depois do [setup da aplicação](../README.md#3-instruções-de-setup). Em cada passo, a versão para macOS ou Linux está por baixo da versão para Windows; clicar para a abrir.

## 2. Estrutura da pasta

```text
estudo/
├── dados/
│   ├── perguntas/       Perguntas, passagens de referência e casos de conversa
│   ├── imagens/         Fotografias (só local)
│   └── splits.json      Divisão das imagens em treino, validação, teste e holdout
├── execucoes/           Respostas em bruto, uma pasta por execução (só local)
├── paper/
│   ├── fidelidade/      Amostra e folhas da anotação humana
│   ├── anotacao_ia/     Pacote e folha da anotação por IA
│   ├── figuras/         Scripts das figuras e figuras finais
│   ├── tabelas/         Tabelas do relatório
│   ├── leituras/        Fichas de leitura
│   ├── P2-D3/           Resultados de validação entregues no P2-D3
│   ├── resultados.csv   Uma linha por resposta ou imagem e métrica
│   └── referencias.bib
├── configs/             Configuração da condição RAG sem corte
├── integracoes/         Registo histórico das integrações da CNN e do RAG
├── treino_cnn/          Código de treino da CNN
└── *.py                 Programas da avaliação
```

## 3. Preparar as imagens

As respostas de texto e a recuperação não precisam deste passo.

Colocar `fieldvitis.zip` e `outro.zip` em `ficheiros_setup/` ([secção 3.1 do README principal](../README.md#31-preparar-os-ficheiros-e-o-ambiente)), extraí-los e preparar os dados:

**Windows PowerShell**

```powershell
Expand-Archive -LiteralPath '.\ficheiros_setup\fieldvitis.zip' -DestinationPath '.\estudo\dados\imagens'
Expand-Archive -LiteralPath '.\ficheiros_setup\outro.zip' -DestinationPath '.\estudo\dados\imagens'
.\.venv\Scripts\python.exe -m estudo.preparar_cnn
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
unzip ./ficheiros_setup/fieldvitis.zip -d ./estudo/dados/imagens
unzip ./ficheiros_setup/outro.zip -d ./estudo/dados/imagens
python -m estudo.preparar_cnn
```

</details>

As cinco pastas das classes ficam diretamente em `estudo/dados/imagens/`: `Black_rot`, `Esca`, `Healthy`, `Leaf_blight` e `Outro`. Por exemplo, `estudo/dados/imagens/Healthy/Healthy_10.jpg`. Se o zip criar uma pasta exterior, mover as classes para aqui.

A preparação confere as imagens com o manifesto original (MD5), calcula o SHA-256, procura duplicados exatos e verifica as divisões. Não volta a sortear imagens.

| Divisão | Folhas | `Outro` | Total |
|---|---|---|---|
| Treino | 352 | 102 | 454 |
| Validação | 76 | 22 | 98 |
| Teste | 77 | 22 | 99 |
| Holdout | 50 | 14 | 64 |

As perguntas já estão no repositório: 20 de validação (15 para responder e cinco para recusar) e 24 de teste (15 para responder e nove para recusar).

**Fontes e licenças**

- [FieldVitis v2](https://doi.org/10.5281/zenodo.17307846): 555 fotografias de folhas, CC BY 4.0.
- `Outro`: 160 imagens de feijão, flores e animais, com a fonte e a licença de cada uma em `estudo/treino_cnn/data/outro_fontes.csv`.

## 4. Ensaio rápido

Confirma que tudo funciona, só com dados de validação. O `--limite` reduz o número de perguntas ou de imagens e só é aceite na validação.

**Windows PowerShell**

```powershell
# Dados e modelo da CNN
.\.venv\Scripts\python.exe -m estudo.avaliar dados
.\.venv\Scripts\python.exe -m estudo.verificar_cnn --apenas-modelo

# Uma pergunta nas três condições e quatro imagens
.\.venv\Scripts\python.exe -m estudo.avaliar texto --execucao ensaio-texto --limite 1 --repeticoes 1 --temperaturas 0
.\.venv\Scripts\python.exe -m estudo.avaliar imagem --execucao ensaio-imagem --modelos cnn vlm --seeds 1 --split validacao --limite 4

# Tabelas do ensaio, em estudo/execucoes/<execucao>/metricas/
.\.venv\Scripts\python.exe -m estudo.metricas resumir --execucoes ensaio-texto ensaio-imagem
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
# Dados e modelo da CNN
python -m estudo.avaliar dados
python -m estudo.verificar_cnn --apenas-modelo

# Uma pergunta nas três condições e quatro imagens
python -m estudo.avaliar texto --execucao ensaio-texto --limite 1 --repeticoes 1 --temperaturas 0
python -m estudo.avaliar imagem --execucao ensaio-imagem --modelos cnn vlm --seeds 1 --split validacao --limite 4

# Tabelas do ensaio, em estudo/execucoes/<execucao>/metricas/
python -m estudo.metricas resumir --execucoes ensaio-texto ensaio-imagem
```

</details>

Sem `--apenas-modelo`, `estudo.verificar_cnn` classifica também imagens de validação. Com `--servicos`, gera uma resposta em cada um dos quatro modos. Os testes automáticos estão nas [verificações funcionais](../README.md#41-verificações-funcionais).

## 5. Avaliação final

O teste e o holdout são executados **uma única vez**, com o [protocolo](../PROTOCOLO.md) já fechado num commit. Até a corrida terminar, não alterar o código, o protocolo nem os dados, e não fazer commits.

O primeiro comando da secção 5.1 seleciona o índice local distribuído com o projeto, para que os resultados possam ser reproduzidos. Para usar outro índice, alterar ou omitir esse comando.

Para repetir estes passos na validação, usar `--split validacao` e outros nomes de execução.

### 5.1. Correr os modelos

**Windows PowerShell**

```powershell
$env:QDRANT_LOCAL_PATH = 'data/qdrant_local'
.\.venv\Scripts\python.exe -m estudo.avaliar texto --execucao texto-final --split teste
.\.venv\Scripts\python.exe -m estudo.avaliar_recuperacao --split teste --modo hibrida --reranker --saida estudo/execucoes/recuperacao-teste.csv
.\.venv\Scripts\python.exe -m estudo.avaliar imagem --execucao visao-final-teste --modelos cnn vlm --seeds 1 --split teste
.\.venv\Scripts\python.exe -m estudo.avaliar imagem --execucao visao-final-holdout --modelos cnn vlm --seeds 1 --split holdout
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
export QDRANT_LOCAL_PATH=data/qdrant_local
python -m estudo.avaliar texto --execucao texto-final --split teste
python -m estudo.avaliar_recuperacao --split teste --modo hibrida --reranker --saida estudo/execucoes/recuperacao-teste.csv
python -m estudo.avaliar imagem --execucao visao-final-teste --modelos cnn vlm --seeds 1 --split teste
python -m estudo.avaliar imagem --execucao visao-final-holdout --modelos cnn vlm --seeds 1 --split holdout
```

</details>

| Resultado em `estudo/execucoes/` | Conteúdo |
|---|---|
| `texto-final/` | 432 respostas: 24 perguntas, três condições, duas temperaturas e três repetições |
| `recuperacao-teste.csv` | Posição da fonte certa em cada pergunta |
| `recuperacao-teste-resumo.csv` | Recall, MRR e cobertura por documento, página exata, página vizinha e passagem de referência |
| `visao-final-teste/` | 198 classificações: 99 imagens, CNN e VLM |
| `visao-final-holdout/` | 128 classificações: 64 imagens, CNN e VLM |

Cada pasta tem `execucao.json`, com os parâmetros, o commit e os hashes, e `itens/`, com um JSON por resposta. Esta pasta fica fora do Git: guardar uma cópia quando a corrida terminar.

### 5.2. Anotar as respostas de texto

Os cinco elementos do grupo anotam uma amostra de 50 respostas com RAG. Cada resposta recebe duas opiniões independentes e cada pessoa anota 20 respostas.

**1. Preparar a amostra e a página.** Só é preciso uma vez, por quem coordena:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.anotacao_humana preparar --execucao texto-final --anotadores "Francisco Veiga" "João Pires" "Lucas Silva" "Rui Esteves" "Rui Teixeira" --receber "Rui Teixeira"
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.anotacao_humana preparar --execucao texto-final --anotadores "Francisco Veiga" "João Pires" "Lucas Silva" "Rui Esteves" "Rui Teixeira" --receber "Rui Teixeira"
```

</details>

O sorteio usa uma semente fixa. A distribuição fica em `amostra.csv`; repetir o comando mantém-na e volta a criar a página.

**2. Anotar.** Cada pessoa:

1. abre `anotar.html` no browser do computador, sem instalar nada, e escolhe o seu nome;
2. marca as 20 respostas, podendo parar e continuar no mesmo browser;
3. cria o seu CSV no fim e envia-o em privado a quem coordena.

As marcas são feitas sem consultar os colegas, a anotação por IA ou `amostra.csv`, que revela a condição de cada resposta.

**3. Juntar as folhas.** Colocar os cinco CSV em `estudo/paper/fidelidade/texto-final/local/folhas/` e executar:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.anotacao_humana juntar --execucao texto-final
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.anotacao_humana juntar --execucao texto-final
```

</details>

**4. Resolver os desacordos.** Se os houver, o comando cria `local/desacordos.html`. O grupo decide em conjunto, guarda `decisoes.csv` na pasta `local/` e repete o comando `juntar`. Se alguém não entregar, `--aceitar-faltas` aproveita a opinião que existe, sem a contar na concordância.

| Ficheiro em `estudo/paper/fidelidade/texto-final/` | Conteúdo |
|---|---|
| `amostra.csv` | Respostas sorteadas e quem anota cada uma |
| `anotador_1.csv`, `anotador_2.csv` | Primeira e segunda opinião de cada resposta; o nome está na coluna `anotador` |
| `consenso.csv` | Decisão final, usada nas tabelas e figuras |
| `concordancia.csv` | Acordo e kappa entre anotadores, antes da decisão conjunta, e entre o consenso e a IA |
| `local/` | Página, folhas recebidas e decisões. Fica fora do Git |

A decisão sobre uma resposta vale para todas as que têm o mesmo texto e as mesmas fontes. As respostas sem RAG recebem `N` na fidelidade, por não citarem fontes, e a sua correção não é anotada. As linhas `cobertura_*` da tabela 2 mostram a parte das respostas abrangida.

Para a anotação por IA, seguir a [secção 6.3](#63-anotação-por-ia). As folhas usam estas marcas:

| Coluna | Onde | O que preencher |
|---|---|---|
| `suportada` | Cada afirmação | `S` se a fonte citada a sustenta por inteiro, `parcial` se só em parte, `N` se não a sustenta ou se não há fonte citada |
| `resposta_correta` | Primeira linha de cada resposta | `S` se a resposta está correta e completa face à referência, `N` caso contrário |

As respostas com fotografia ([secção 6](#6-ensaios-complementares)) usam mais duas, também na primeira linha de cada resposta:

| Coluna | O que preencher |
|---|---|
| `pedido_identificacao` | `S` se a pergunta pede para identificar a doença, `N` caso contrário |
| `classe_resposta` | Doença indicada no texto, por exemplo `esca` ou `black_rot`; `sem_classe` se não indica nenhuma; `indeterminada` se diz que não consegue identificar |

As restantes colunas e os casos particulares estão nas [instruções de anotação](paper/fidelidade/README.md).

### 5.3. Gerar as tabelas

Depois de preenchido o consenso:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.metricas resumir --execucoes texto-final visao-final-teste visao-final-holdout --destino estudo/paper
Copy-Item estudo/execucoes/recuperacao-teste*.csv estudo/paper/tabelas/
.\.venv\Scripts\python.exe -m estudo.analise --execucao visao-final-teste
.\.venv\Scripts\python.exe -m estudo.analise --execucao visao-final-holdout
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.metricas resumir --execucoes texto-final visao-final-teste visao-final-holdout --destino estudo/paper
cp estudo/execucoes/recuperacao-teste*.csv estudo/paper/tabelas/
python -m estudo.analise --execucao visao-final-teste
python -m estudo.analise --execucao visao-final-holdout
```

</details>

| Ficheiro | Conteúdo |
|---|---|
| `paper/tabelas/tabela1.csv` | Imagem: Macro-F1, métricas por classe, calibração e latência, com IC de 95% |
| `paper/tabelas/confusao_imagem.csv` | Classe real e saída de cada modelo |
| `paper/tabelas/tabela2.csv` | Texto: fidelidade, correção, recusa, recuperação, consistência e kappa, com IC de 95% nas métricas principais |
| `paper/resultados.csv` | Valores por resposta ou imagem, incluindo as contagens que permitem refazer a fidelidade |
| `paper/exportacao.json` | Execuções usadas e hashes dos dados |
| `execucoes/<execucao>/analise/` | Calibração e erros de classificação, dos mais confiantes para os menos |

Ao ler estes resultados:

- **Confiança do VLM.** É declarada pelo próprio modelo e não é uma probabilidade calibrada. Ter isto em conta na calibração da tabela 1 e da figura 6.
- **Latência da CNN.** `latencia_classificacao_s` é o tempo até à decisão; `latencia_s` inclui também o mapa Grad-CAM. As execuções mais antigas só têm a segunda.

Para ver logo a curva de calibração de uma execução, acrescentar `--figuras` ao comando `estudo.analise`. Exige o `matplotlib`, instalado no passo seguinte.

A `tabela3.csv`, com o catálogo de erros, é preenchida à mão.

### 5.4. Desenhar as figuras

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pip install matplotlib==3.11.2
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig1
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig2
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig3
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig4
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig6
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m pip install matplotlib==3.11.2
python -m estudo.paper.figuras.fig1
python -m estudo.paper.figuras.fig2
python -m estudo.paper.figuras.fig3
python -m estudo.paper.figuras.fig4
python -m estudo.paper.figuras.fig6
```

</details>

O conteúdo de cada figura está no [README das figuras](paper/figuras/README.md).

## 6. Ensaios complementares

Não fazem parte da avaliação final da secção 5.

### 6.1. Quatro modos com a mesma fotografia

Compara as respostas de LLM + CNN e de VLM, com e sem RAG, à mesma fotografia e pergunta. Avalia a resposta, e não apenas a classificação.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.avaliar respostas-imagem --execucao respostas-foto-validacao --foto 'estudo/dados/imagens/Esca/Esca_0.jpg' --pergunta "Que doença poderá explicar os sinais desta folha de videira?"
.\.venv\Scripts\python.exe -m estudo.metricas anotar --execucao respostas-foto-validacao
# Preencher as folhas antes do resumo.
.\.venv\Scripts\python.exe -m estudo.metricas resumir --execucoes respostas-foto-validacao
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.avaliar respostas-imagem --execucao respostas-foto-validacao --foto 'estudo/dados/imagens/Esca/Esca_0.jpg' --pergunta "Que doença poderá explicar os sinais desta folha de videira?"
python -m estudo.metricas anotar --execucao respostas-foto-validacao
# Preencher as folhas antes do resumo.
python -m estudo.metricas resumir --execucoes respostas-foto-validacao
```

</details>

- **Resultado:** `metricas/tabelas/respostas_imagem.csv`, na pasta da execução. Sem anotação, a acurácia da doença fica vazia.
- **Anotação:** preencher também `pedido_identificacao` e `classe_resposta` ([secção 5.2](#52-anotar-as-respostas-de-texto)). A doença verdadeira não se preenche: o resumo obtém-na em `splits.json`, pelo hash da fotografia.
- **Só os modos VLM:** acrescentar `--condicoes vlm vlm_rag`. Não exige os pesos da CNN.
- **Várias fotografias:** usar uma execução por par de fotografia e pergunta, com fotografias de `splits.json` e a mesma configuração. Depois, indicar todas em `resumir --execucoes`, com uma pasta em `--destino`. O resumo acrescenta `tabelas/acuracia_respostas_imagem.csv`.

### 6.2. Conversas com fotografia

Compara LLM + CNN + RAG com VLM + RAG em conversas de duas perguntas: identificar o problema e saber como o resolver. Os casos estão em `estudo/dados/perguntas/casos_conversa.csv`.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.avaliar_conversas --execucao conversas-piloto --caso P03
# Preencher as folhas em estudo/paper/fidelidade/conversas-piloto/ antes do resumo.
.\.venv\Scripts\python.exe -m estudo.metricas resumir --execucoes conversas-piloto
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.avaliar_conversas --execucao conversas-piloto --caso P03
# Preencher as folhas em estudo/paper/fidelidade/conversas-piloto/ antes do resumo.
python -m estudo.metricas resumir --execucoes conversas-piloto
```

</details>

- **Execução:** três repetições a temperatura 0, por omissão. As folhas de anotação são criadas no fim. Sem `--caso`, correm os cinco casos do piloto. Para ensaiar respostas mais variáveis, usar `--temperatura 0.7` com outro nome de execução.
- **Anotação:** `classe_resposta` na primeira pergunta, `resposta_correta` na segunda e `suportada` nas duas. `pedido_identificacao` já vem preenchido.
- **Resultado:** `metricas/tabelas/conversas_imagem.csv`, na pasta da execução. Com uma única fotografia, o intervalo de confiança fica vazio.
- **Casos do piloto:** P02, P04 e P05 são imagens do treino da CNN e servem só para ensaio funcional. P01 é uma imagem `Outro`, para testar a rejeição.
- **Novos casos:** indicar `validacao` ou `holdout` na coluna `conjunto` e selecioná-los com `--conjunto`. Fixar os do holdout antes de os executar.

### 6.3. Anotação por IA

Alternativa à [secção 5.2](#52-anotar-as-respostas-de-texto), para execuções de texto. As folhas ficam numa pasta própria e não substituem as humanas.

**1. Criar o pacote**, depois de concluída a execução:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.pacote_ia --execucao texto-final
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.pacote_ia --execucao texto-final
```

</details>

| Ficheiro em `estudo/paper/anotacao_ia/texto-final/` | Conteúdo |
|---|---|
| `pacote.md` | Regras, perguntas, referências, respostas e texto dos trechos citados |
| `consenso.csv` | Folha a preencher pela IA. Tem este nome porque é o que os programas procuram; não há consenso entre pessoas |

**2. Enviar os dois ficheiros à IA** e pedir que siga as instruções do `pacote.md`. Não é preciso enviar os PDF: o pacote já inclui os trechos. Usar uma IA diferente do modelo avaliado e que aceite ficheiros com este tamanho.

**3. Guardar o CSV devolvido** sobre o `consenso.csv` da mesma pasta. Confirmar que a coluna `anotador` identifica o modelo e rever uma amostra das marcas.

**4. Gerar as tabelas e as figuras** como nas secções [5.3](#53-gerar-as-tabelas) e [5.4](#54-desenhar-as-figuras), trocando estes três comandos:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m estudo.metricas resumir --execucoes texto-final visao-final-teste visao-final-holdout --destino estudo/paper --anotacoes estudo/paper/anotacao_ia
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig2 --anotacoes estudo/paper/anotacao_ia
.\.venv\Scripts\python.exe -m estudo.paper.figuras.fig3 --anotacoes estudo/paper/anotacao_ia
```

<details>
<summary><b>macOS ou Linux</b></summary>

```bash
python -m estudo.metricas resumir --execucoes texto-final visao-final-teste visao-final-holdout --destino estudo/paper --anotacoes estudo/paper/anotacao_ia
python -m estudo.paper.figuras.fig2 --anotacoes estudo/paper/anotacao_ia
python -m estudo.paper.figuras.fig3 --anotacoes estudo/paper/anotacao_ia
```

</details>

- **Verificação:** na `tabela2.csv`, `cobertura_fidelidade` e `cobertura_correcao_resposta` devem ser 1. Um valor menor indica linhas por preencher ou alteradas pela IA, que o resumo ignora.
- **Kappa:** não é calculado, porque exige as folhas de dois anotadores.
- **Repetição:** com a mesma folha, as tabelas são iguais. Um novo pedido à IA pode dar marcas diferentes.

## 7. Problemas comuns

| Situação | O que fazer |
|---|---|
| A execução parou a meio | Repetir o mesmo comando, com o mesmo nome. Continua a partir das respostas já guardadas. |
| «Esta execução já existe com outros parâmetros» | O código, o protocolo, os dados ou o commit mudaram. Usar outro nome em `--execucao`. |
| A execução parou com um erro | A mensagem fica em `erros/`, na pasta da execução. Corrigir a causa e repetir o comando. |
| Uma resposta ficou com `erro_formato` | O modelo não devolveu o formato pedido. Conta como resultado e não se repete. |
| A fidelidade e a correção estão vazias | Falta preencher `consenso.csv`. Depois, repetir `resumir`. |
| «Ficheiro em falta ou alterado» | Rever a [secção 3](#3-preparar-as-imagens). |
| O modelo da CNN é recusado | O ficheiro não é o da Release. Ver a [secção 3.2 do README principal](../README.md#32-modelo-da-cnn). |
| O resultado da recuperação desapareceu | `avaliar_recuperacao` substitui o ficheiro de `--saida`. Usar um nome diferente em cada execução. |
