# P2 · Tema F — Assistente da Vinha

**Aprendizagem Profunda Aplicada · TP2 · Grupo 2**

> **Continuidade.** Este repositório continua, a partir do commit `6c25e40`, o trabalho de [Assistente-de-doen-as-da-vinha](https://github.com/DeepLearningTeam/Assistente-de-doen-as-da-vinha), onde está o histórico de desenvolvimento até 15/12/2026, acessível aos docentes. Os commits citados até essa data no `AI_LOG.md` e nos restantes ficheiros referem-se a esse repositório.

## 1. Objetivo

A aplicação ajuda a interpretar uma fotografia de uma folha de videira e a esclarecer perguntas sobre viticultura em português. Nos modos com RAG, procura passagens no corpus, explica a informação e liga as afirmações à página e data da fonte. Quando a evidência é insuficiente, indica-o na conversa.

## 2. Estrutura do repositório

```text
DL_P2_TP2-G2/
├── README.md, PROTOCOLO.md, AI_LOG.md
├── app/                      Interface Gradio
├── src/                      Visão, corpus, índice e conversa
├── configs/                  Modelos, modos da aplicação e parâmetros
├── data/
│   ├── corpus.csv            Metadados, licenças, URLs e SHA-256
│   ├── originais/cnn/
│   │   └── splits.json       Ordem original das classes da CNN
│   ├── docs/                 Pasta local dos PDF
│   ├── chats/                Conversas guardadas localmente
│   └── modelo_keras_cnn/     Pesos da CNN e instruções de instalação
├── ficheiros_setup/          Pasta local dos ficheiros recebidos
├── estudo/                   Avaliação, anotações e materiais do relatório
│   └── treino_cnn/           Código de treino da CNN (notebooks e dados das partições)
├── tests/                    Testes da aplicação e do estudo
└── requirements.txt
```

## 3. Instruções de setup

A configuração recomendada utiliza o índice pronto, descarregado e colocado em `data/qdrant_local/`. Não exige `.env`, servidor Qdrant, PDF locais nem reconstrução do índice. Em alternativa, o índice pode ser construído localmente a partir dos PDF ([secção 7](#7-preparação-documental-opcional)).

### 3.1. Preparar os ficheiros e o ambiente

Clonar o repositório ou descompactar o projeto e abrir um terminal na pasta raiz. Instalar o [Python 3.14](https://www.python.org/downloads/) e o [Ollama](https://ollama.com/download).

**Ficheiros de setup**

Os ficheiros de setup estão em dois locais: a pasta partilhada do Google Drive e a Release `modelo-cnn-v2` do repositório. **A pasta do Drive só está acessível aos membros do grupo e aos docentes.**

**[Pasta partilhada no Google Drive](https://drive.google.com/drive/folders/1rrQeDM4d3ef8CIaXXux9xyR92oFZcY3C)**

Colocar os ficheiros do Drive em `ficheiros_setup/`, na raiz do projeto. O modelo da CNN pode ser descarregado manualmente da Release para a mesma pasta; caso contrário, os comandos da [secção 3.2](#32-modelo-da-cnn) descarregam-no.

| Ficheiro | Local | Utilização |
|---|---|---|
| `qdrant_local.zip` | [Drive](https://drive.google.com/drive/folders/1rrQeDM4d3ef8CIaXXux9xyR92oFZcY3C) | [Índice pronto](#33-índice-dos-documentos) dos documentos, para os modos com RAG |
| `resnet50_seed1.keras` | [Release](https://github.com/DeepLearningTeam/DL_P2_TP2-G2/releases/tag/modelo-cnn-v2) | [Modelo da CNN](#32-modelo-da-cnn), para analisar fotografias nos modos com CNN |
| `fieldvitis.zip` | [Drive](https://drive.google.com/drive/folders/1rrQeDM4d3ef8CIaXXux9xyR92oFZcY3C) | Fotografias de folhas de videira para a [avaliação de imagens](#35-ficheiros-para-o-estudo) |
| `outro.zip` | [Drive](https://drive.google.com/drive/folders/1rrQeDM4d3ef8CIaXXux9xyR92oFZcY3C) | Imagens da classe `Outro` para preparar os dados de avaliação |
| `docs_do_corpus.zip` | [Drive](https://drive.google.com/drive/folders/1rrQeDM4d3ef8CIaXXux9xyR92oFZcY3C) | [Importação opcional dos PDF](#71-importar-os-pdf), para construir o índice localmente |
| `.env` | [Drive](https://drive.google.com/drive/folders/1rrQeDM4d3ef8CIaXXux9xyR92oFZcY3C) | Credenciais do servidor Qdrant partilhado, só para os membros do grupo. Não é necessário para utilizar a aplicação ([variáveis de ambiente](#33-índice-dos-documentos)). |

**Ambiente Python**

**Windows PowerShell**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Se o launcher `py -3.14` não reconhecer o Python instalado, verificar `python --version`. Se indicar Python 3.14, o ambiente pode ser criado com `python -m venv .venv`.

Os comandos Python para PowerShell usam diretamente o executável do ambiente virtual. Executar os comandos a partir da pasta raiz do projeto.

**Ativação opcional no PowerShell**

Para ativar o ambiente virtual, caso o PowerShell bloqueie o script `Activate.ps1`, executar os dois comandos seguintes na mesma janela.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

O âmbito `Process` limita o bypass à sessão atual. A alteração termina quando a sessão é fechada.

**macOS ou Linux**

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Ollama e modelos de linguagem**

A aplicação usa dois modelos locais, servidos pelo Ollama:

| Modelo | Utilização | Tamanho |
|---|---|---|
| `qwen3:1.7b-q4_K_M` | Etapa de âmbito em todos os modos e respostas nos modos LLM | 1,4 GB |
| `qwen2.5vl:3b-q4_K_M` | Análise da fotografia e respostas nos modos VLM | 3,2 GB |

1. Instalar o Ollama a partir da [página de descarga](https://ollama.com/download). No Windows e no macOS, o Ollama fica a correr em segundo plano depois de instalado.
2. Confirmar que o serviço responde. O comando seguinte lista os modelos instalados; se indicar que não consegue ligar-se ao Ollama, executar `ollama serve` noutro terminal e mantê-lo aberto.

   ```bash
   ollama list
   ```

3. Descarregar os dois modelos. A descarga só é feita uma vez.

   ```bash
   ollama pull qwen3:1.7b-q4_K_M
   ollama pull qwen2.5vl:3b-q4_K_M
   ```

4. Confirmar que ambos aparecem em `ollama list` e experimentar o modelo de texto:

   ```bash
   ollama run qwen3:1.7b-q4_K_M "Responde apenas: olá"
   ```

O Ollama tem de estar a correr sempre que a aplicação é utilizada. A aplicação liga-se a `http://127.0.0.1:11434`; para outro endereço, definir `OLLAMA_BASE_URL` no `.env` ([variáveis de ambiente](#33-índice-dos-documentos)).

### 3.2. Modelo da CNN

O modelo de imagem, `resnet50_seed1.keras` (ResNet50 seed 1, cinco classes), está publicado na Release [`modelo-cnn-v2`](https://github.com/DeepLearningTeam/DL_P2_TP2-G2/releases/tag/modelo-cnn-v2) (283 MB). O código de treino está em [`estudo/treino_cnn/`](estudo/treino_cnn/README.md). Os comandos seguintes colocam o modelo em `data/modelo_keras_cnn/resnet50_seed1.keras` e mostram o seu SHA-256. Se o ficheiro já estiver em `ficheiros_setup/`, é copiado; caso contrário, é descarregado da Release:

**Windows PowerShell**

```powershell
$modelo = '.\data\modelo_keras_cnn\resnet50_seed1.keras'
if (Test-Path '.\ficheiros_setup\resnet50_seed1.keras') {
    Copy-Item '.\ficheiros_setup\resnet50_seed1.keras' $modelo
} else {
    $urlModelo = 'https://github.com/DeepLearningTeam/DL_P2_TP2-G2/releases/download/modelo-cnn-v2/resnet50_seed1.keras'
    Invoke-WebRequest -Uri $urlModelo -OutFile $modelo
}
(Get-FileHash $modelo -Algorithm SHA256).Hash
```

**macOS ou Linux**

```bash
if [ -f ./ficheiros_setup/resnet50_seed1.keras ]; then
    cp ./ficheiros_setup/resnet50_seed1.keras ./data/modelo_keras_cnn/
else
    curl -L -o ./data/modelo_keras_cnn/resnet50_seed1.keras \
        https://github.com/DeepLearningTeam/DL_P2_TP2-G2/releases/download/modelo-cnn-v2/resnet50_seed1.keras
fi
shasum -a 256 ./data/modelo_keras_cnn/resnet50_seed1.keras
```

O hash deve ser `385083d14e04fb23a4bfde46737eae4e06d5f4e9ff731ee36ba5779f946c7d8e` (o PowerShell mostra-o em maiúsculas). O avaliador do estudo recusa um modelo com outro hash.

### 3.3. Índice dos documentos

Os modos com RAG consultam a coleção Qdrant **`videira_fitossanidade`**: 989 passagens de 14 documentos. O Qdrant funciona em modo local, dentro do processo Python, sem servidor nem credenciais. A instalação de `requirements.txt` já inclui o cliente necessário.

**Opção A (recomendada) — Índice pronto**

O ficheiro `qdrant_local.zip`, colocado em `ficheiros_setup/` na [secção 3.1](#31-preparar-os-ficheiros-e-o-ambiente), contém uma cópia exata da coleção utilizada pelo grupo nos ensaios. O comando seguinte extrai-o para `data/qdrant_local/`:

**Windows PowerShell**

```powershell
Expand-Archive -LiteralPath '.\ficheiros_setup\qdrant_local.zip' -DestinationPath '.\data'
```

**macOS ou Linux**

```bash
unzip ./ficheiros_setup/qdrant_local.zip -d ./data
```

Não é necessário criar o `.env`. Quando `QDRANT_URL` e `QDRANT_LOCAL_PATH` não estão definidas, a aplicação usa automaticamente `data/qdrant_local/`.

**Opção B — Construir o índice localmente**

Sem o índice pronto, importar os PDF e construir o índice seguindo as secções [7.1](#71-importar-os-pdf) e [7.2](#72-construir-o-índice-localmente). A construção pode demorar dezenas de minutos num computador sem GPU, conforme o processador, e não exige programas adicionais. A fase mais longa é a dos embeddings (barra `Batches`), que pode parecer parada vários minutos em cada lote. Com o comando indicado, reproduz o índice utilizado nos ensaios.

**Confirmar o índice e experimentar uma pesquisa**

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m src.indice info
.\.venv\Scripts\python.exe -m src.indice pesquisar "Por onde pode entrar na videira o fungo associado à eutipiose?"
```

**macOS ou Linux**

```bash
python -m src.indice info
python -m src.indice pesquisar "Por onde pode entrar na videira o fungo associado à eutipiose?"
```

O primeiro comando deve mostrar a coleção, 989 pontos, os documentos e eventuais documentos em falta. Com o índice pronto, `payloads_sha256` deve ser `508335824f06281c6192dcab88afcb9ef301769b878ae8c8a282b62aec0f89c0`. O hash confirma os textos e metadados das passagens, não a origem dos vetores: os pesos do BGE-M3, a sua revisão, o BM25 português e a extração constam dos registos de construção da coleção. O segundo comando deve devolver passagens com documento, página, score e texto. Ambos só leem o índice.

A primeira pesquisa descarrega os modelos de recuperação (BGE-M3 e reranker), que ocupam vários GB. É necessária uma ligação à Internet para a descarga. O aviso da Hugging Face sobre `HF_TOKEN` e as barras `Loading weights` são normais e não exigem qualquer ação.

**Variáveis de ambiente (opcionais)**

Para alterar o índice utilizado, copiar `.env.example` para `.env` e preencher as variáveis necessárias. As variáveis da sessão têm prioridade sobre o ficheiro. Após alterar a configuração, reiniciar a aplicação.

| Variável | Utilização |
|---|---|
| `QDRANT_LOCAL_PATH` | Pasta de outro índice local. Tem prioridade sobre as restantes opções. |
| `QDRANT_COLECAO` | Nome da coleção. Por omissão, `videira_fitossanidade`. |
| `QDRANT_URL`, `QDRANT_API_KEY` | Servidor Qdrant partilhado, utilizado só pelos membros do grupo, com o `.env` da pasta do Drive. Sem `QDRANT_LOCAL_PATH`, tem prioridade sobre `data/qdrant_local/`. |
| `OLLAMA_BASE_URL` | Endereço do Ollama. Por omissão, `http://127.0.0.1:11434`. |

O `.env` fica fora do Git. O `.env.example` não contém credenciais.

Os membros do grupo com acesso ao servidor podem gerar o índice pronto a partir da coleção partilhada. O comando só lê o servidor, recusa sobrescrever um destino existente e confirma que os payloads copiados têm o mesmo hash:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m src.indice exportar --destino .\data\qdrant_local_exportado
```

**macOS ou Linux**

```bash
python -m src.indice exportar --destino ./data/qdrant_local_exportado
```

### 3.4. Abrir a interface

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m app.app
```

**macOS ou Linux**

```bash
python -m app.app
```

Abrir o endereço local indicado no terminal.

### 3.5. Ficheiros para o estudo

Com `fieldvitis.zip` (folhas de videira) e `outro.zip` (classe `Outro`) em `ficheiros_setup/` ([secção 3.1](#31-preparar-os-ficheiros-e-o-ambiente)), os comandos seguintes extraem as imagens e preparam os dados de avaliação. Executá-los a partir da raiz do projeto.

**Windows PowerShell**

```powershell
Expand-Archive -LiteralPath '.\ficheiros_setup\fieldvitis.zip' -DestinationPath '.\estudo\dados\imagens'
Expand-Archive -LiteralPath '.\ficheiros_setup\outro.zip' -DestinationPath '.\estudo\dados\imagens'
.\.venv\Scripts\python.exe -m estudo.preparar_cnn
```

**macOS ou Linux**

```bash
unzip ./ficheiros_setup/fieldvitis.zip -d ./estudo/dados/imagens
unzip ./ficheiros_setup/outro.zip -d ./estudo/dados/imagens
python -m estudo.preparar_cnn
```

Os detalhes da preparação estão no [README do estudo](estudo/README.md#3-preparar-as-imagens).

## 4. Utilização da aplicação

Introduzir uma pergunta, anexar uma fotografia JPG ou PNG, ou combinar as duas entradas. Os quatro modos aceitam texto. Uma fotografia enviada é sempre analisada.

| Modo | Quem analisa a fotografia | Quem responde | Consulta ao corpus |
|---|---|---|---|
| LLM + CNN + RAG | CNN | Qwen3 | Sim |
| LLM + CNN | CNN | Qwen3 | Não |
| VLM | Qwen2.5-VL | Qwen2.5-VL | Não |
| VLM + RAG | Qwen2.5-VL | Qwen2.5-VL | Sim |

Em todos os modos, uma etapa de âmbito com o Qwen3 classifica a mensagem: pergunta, saudação ou tema alheio; se continua a anterior; se se refere à fotografia; se faz vários pedidos; se corrige a hipótese visual. O âmbito nunca impede uma resposta: a pesquisa usa sempre a pergunta escrita e só o corte decide a recusa.

A análise de uma nova fotografia inicia outro caso na mesma conversa. Com fotografia no turno, a pesquisa junta sempre o nome da hipótese. Sem nova fotografia, junta-o quando o âmbito liga a mensagem ao caso; uma pergunta geral segue sem a hipótese. A opção **Voltar a usar a última fotografia** está disponível quando a imagem do último turno com fotografia ficou guardada. A hipótese visual aparece em separado e deve ser confirmada. Nos modos CNN, imagens classificadas como `Outro` ou com baixa confiança são rejeitadas. Os critérios estão no [protocolo](PROTOCOLO.md#7-configuração-e-seleção-de-modelo).

Saudações e pedidos fora da viticultura seguem o percurso comum; se não houver fonte, a recusa indica o tipo de perguntas a que o assistente responde. Num pedido com várias perguntas, a recusa sugere fazer uma de cada vez; numa pergunta sobre uma folha sem fotografia, sugere anexá-la. Uma correção escrita da hipótese visual («não é X, é Y») passa a ser a identificação usada nas perguntas seguintes do caso; só é aceite se o nome indicado constar da mensagem. Num seguimento, a pesquisa junta a pergunta anterior e a geração recebe só as perguntas anteriores, nunca as respostas. Mudar de modo mantém o histórico. Para comparar modos, iniciar uma **Nova conversa** por condição e selecionar o modo pretendido. Uma nova conversa repõe LLM + CNN + RAG. As conversas são guardadas automaticamente após cada resposta em `data/chats/`.

Nos modos RAG, cada citação liga à página da fonte. O painel lateral mostra um cartão por passagem citada, com um excerto e os dados da fonte.

### 4.1. Verificações funcionais

Os testes da aplicação e do estudo, bem como os ensaios com serviços reais, podem ser executados com:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.verificar --sem-rag
.\.venv\Scripts\python.exe -m src.verificar --rag
.\.venv\Scripts\python.exe -m src.verificar --indice-local
```

**macOS ou Linux**

```bash
python -m unittest discover -s tests -v
python -m src.verificar --sem-rag
python -m src.verificar --rag
python -m src.verificar --indice-local
```

`--sem-rag` usa o Qwen3 real e proíbe qualquer acesso ao Qdrant. `--rag` verifica a recuperação de D02 p. 6, a citação final e a recusa de uma pergunta fictícia sem suporte. `--indice-local` exige os PDF importados e testa uma amostra de D02 numa coleção temporária local. Cada execução cria uma pasta datada em `data/verificacoes/`, com JSON e hashes do código, configuração e protocolo. Estes são ensaios de funcionamento, não resultados científicos.

## 5. Avaliação e análise dos resultados

Os comandos para executar os ensaios, anotar as respostas e analisar os resultados estão no [README do estudo](estudo/README.md). A metodologia está descrita no [protocolo](PROTOCOLO.md).

## 6. Dados e referências

- **Corpus** · `data/corpus.csv` conserva 19 registos, incluindo as licenças e os URLs. A coluna `indexar` seleciona 14 documentos com o valor `sim`. D07 fica excluído da indexação. D10–D12 e D14 ficam reservados para avaliar a recusa. Os PDF e as imagens são ficheiros locais; o índice pode ser o índice pronto, uma coleção construída localmente ou a coleção partilhada do grupo.
- **Documentação técnica** · [ChatOllama](https://docs.langchain.com/oss/python/integrations/chat/ollama) · [Gradio](https://www.gradio.app/docs/gradio/blocks)

**Apoio técnico experimental.** Confirmar produtos e doses na DGAV ou com um técnico. [Consulta SIFITO](https://www.dgav.pt/medicamentos/conteudo/produtos-fitofarmaceuticos/divulgacao/)

O registo histórico da integração CNN está em [INTEGRACAO_CNN.md](estudo/integracoes/INTEGRACAO_CNN.md). O do RAG está em [INTEGRACAO_RAG.md](estudo/integracoes/INTEGRACAO_RAG.md).

## 7. Preparação documental opcional

Estas operações permitem importar os PDF e construir o índice localmente. Com o índice pronto da [secção 3.3](#33-índice-dos-documentos), não são necessárias.

### 7.1. Importar os PDF

Com `docs_do_corpus.zip` em `ficheiros_setup/` ([secção 3.1](#31-preparar-os-ficheiros-e-o-ambiente)), o comando seguinte extrai os PDF para `data/docs/` e identifica-os pelo SHA-256. Se o ZIP estiver noutro local, indicar o caminho entre aspas.

O ZIP não inclui o D07 e o D14, cuja reprodução não é autorizada. A importação indica-os em falta; não são necessários, porque não são indexados.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m src.corpus importar '.\ficheiros_setup\docs_do_corpus.zip'
```

**macOS ou Linux**

```bash
python -m src.corpus importar './ficheiros_setup/docs_do_corpus.zip'
```

Para tentar obter os PDF pelos URLs registados:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m src.corpus descarregar
```

**macOS ou Linux**

```bash
python -m src.corpus descarregar
```

### 7.2. Construir o índice localmente

Este passo substitui o índice pronto ou serve para reconstruir e testar o índice. A construção reutiliza a extração Markdown por página, limpeza, divisão por cabeçalhos e chunks de 1200 carateres com sobreposição de 200 da implementação original. Utiliza os PDF importados em `data/docs/`, confirmados por SHA-256, e exclui D07, D10–D12 e D14. O OCR das páginas digitalizadas usa o RapidOCR, instalado com `requirements.txt`.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m src.ingestao --local .\data\qdrant_local
```

**macOS ou Linux**

```bash
python -m src.ingestao --local ./data/qdrant_local
```

O comando cria a coleção `videira_fitossanidade` em `data/qdrant_local/`, a pasta que a aplicação usa sem `.env`. Em seguida, confirmar o índice com os comandos da [secção 3.3](#33-índice-dos-documentos) («Confirmar o índice e experimentar uma pesquisa»). Num índice reconstruído, `payloads_sha256` difere do índice pronto apenas pelo motivo indicado abaixo.

O comando recusa reutilizar uma coleção já existente e não apaga dados. Se `data/qdrant_local/` já contiver o índice pronto, construir noutra pasta e indicá-la no `.env` com `QDRANT_LOCAL_PATH` (por exemplo, `QDRANT_LOCAL_PATH=data/qdrant_reconstruido`). Fechar a aplicação antes de abrir o mesmo índice local noutro processo.

**Reprodução do índice dos ensaios.** O comando usa a extração com que o grupo construiu a coleção dos ensaios: PyMuPDF4LLM 2.0 com RapidOCR, sem remover as etiquetas `<mark>` do texto. As versões estão fixadas em `requirements.txt`. Numa reconstrução de teste, o índice ficou com as mesmas 989 passagens do índice pronto: mesmo texto, mesma página e mesmo identificador. Nas 20 perguntas de validação, a recuperação devolveu as mesmas passagens pela mesma ordem. O `payloads_sha256` difere apenas no campo `estado_fonte` de D08, D13 e D15–D19, que passou de `condicional` para `sim` numa atualização posterior de `data/corpus.csv`. A pesquisa aceita os dois valores.

O comando aceita ainda `--ocr off`, que usa só o texto extraível dos PDF. Essa opção produz outras passagens e não reproduz o índice dos ensaios.

## 8. Contribuições

Contributo de cada elemento, segundo a taxonomia CRediT.

| Elemento | CRediT |
|---|---|
| Francisco Veiga (82066) | Conceptualization; Data curation; Investigation; Methodology; Resources; Software; Validation; Writing – review & editing |
| João Pires (81351) | Conceptualization; Data curation; Formal analysis; Investigation; Methodology; Resources; Software; Validation; Visualization; Writing – review & editing |
| Lucas Silva (81362) | Conceptualization; Data curation; Investigation; Methodology; Resources; Software; Validation; Writing – review & editing |
| Rui Teixeira (77411) | Conceptualization; Data curation; Formal analysis; Investigation; Methodology; Resources; Software; Validation; Visualization; Writing – review & editing |
| Rui Esteves (78779) | Conceptualization; Formal analysis; Resources; Software; Validation; Visualization; Writing – review & editing |
