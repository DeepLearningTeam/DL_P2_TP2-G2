# Treino da CNN

Código com que foi treinado o modelo de imagem da aplicação: a ResNet50 seed 1 com cinco classes (CNN v2). A aplicação não importa esta pasta. Usa o modelo publicado na Release e a inferência em [`src/cnn_resnet.py`](../../src/cnn_resnet.py).

## Origem

Os ficheiros são cópias exatas, byte a byte, do repositório [`franciscorafael-dotcom/DL_P2_TP2_G2-F1`](https://github.com/franciscorafael-dotcom/DL_P2_TP2_G2-F1), no commit `6b8f1dd` (22/11/2026). Os notebooks, o `predict.py` e o `requirements.txt` coincidem também com os materiais recebidos na integração da CNN v2, conservados no commit `14c2618` deste repositório ([INTEGRACAO_CNN.md](../integracoes/INTEGRACAO_CNN.md)).

## Conteúdo

| Ficheiro | Utilização |
|---|---|
| `notebooks/preparacao_dados_fieldvitis.ipynb` | Manifesto e verificação de qualidade das imagens do FieldVitis, holdout e divisões por seed |
| `notebooks/criar_classe_outro.ipynb` | Classe `Outro`: 160 imagens que não são folhas, com as fontes em `data/outro_fontes.csv` |
| `notebooks/treino_cnn_4modelos.ipynb` | Treino e comparação dos quatro modelos, escolha do modelo da aplicação e do limiar de rejeição |
| `inference/predict.py` | Inferência de referência do código original |
| `data/` | Manifestos, holdout, fontes da classe `Outro` e `splits.json` (SHA-256 `8e69c20751746722…`) |
| `requirements.txt` | Dependências do ambiente de treino |

## Treino

- **Modelos:** ResNet50, ConvNeXt-Tiny, DenseNet121 e ViT-B/16, pré-treinados no ImageNet.
- **Classes**, por esta ordem: `Black_rot`, `Esca`, `Healthy`, `Leaf_blight`, `Outro`.
- **Partições:** seeds 0, 1 e 2, definidas em `data/splits.json`. O holdout fica fora do treino e da escolha do modelo.
- **Imagens:** padding preto até 224 × 224 (bilinear).
- **Fase 1:** só a camada final, com a base congelada; 5 épocas, Adam com taxa de aprendizagem 1e-3.
- **Fase 2:** fine-tuning da rede toda; até 25 épocas, Adam com 1e-5, com paragem antecipada pela Macro-F1 de validação.
- **Batch:** 32 nas CNN e 16 no ViT-B/16.
- **Pesos das classes:** inversamente proporcionais à frequência no treino.

## Modelo da aplicação

O notebook de treino escolhe a ResNet50 seed 1 (`MODELO_APP`, `SEED_APP`). A rejeição por confiança usa o percentil 5 da confiança nas folhas bem classificadas da validação, arredondado a 0,58 (`LIMIAR_CONFIANCA` em `src/cnn_resnet.py`).

O modelo, `resnet50_seed1.keras` (SHA-256 `385083d14e04fb23a4bfde46737eae4e06d5f4e9ff731ee36ba5779f946c7d8e`), está publicado na Release [`modelo-cnn-v2`](https://github.com/DeepLearningTeam/Assistente-de-doen-as-da-vinha/releases/tag/modelo-cnn-v2). A instalação na aplicação está na [secção 3.2 do README](../../README.md#32-modelo-da-cnn).

## Resultados do treino

Os resultados na validação estão em [`estudo/paper/P2-D3/Treino_CNNs_Vit/`](../paper/P2-D3/Treino_CNNs_Vit/), fora desta pasta para que ela se mantenha igual ao repositório de origem:

| Ficheiro | Conteúdo |
|---|---|
| `treino_cnn_resumo.csv` | Uma linha por modelo: média e desvio-padrão das três seeds (Macro-F1 das doenças, acurácia nas folhas, rejeições de `Outro` e de folhas), tempo de treino, parâmetros, latência e modelo usado na aplicação |
| `treino_cnn_por_seed.csv` | Uma linha por modelo e seed: as mesmas métricas, épocas de fine-tuning e tempo de treino |

Os ficheiros foram fornecidos pelo responsável pela classificação e são usados no [README do P2-D3](../paper/P2-D3/README.md).

## Execução

O notebook de treino está preparado para o Google Colab com GPU. No Colab, a célula de preparação do ambiente:

- monta o Google Drive;
- clona o repositório de origem;
- extrai `fieldvitis.zip` e `outro.zip` da raiz do Drive (`MyDrive`) para `data/fieldvitis/`;
- guarda os modelos e as previsões em `MyDrive/P2_runs_cnn_vit`.

Os ficheiros `fieldvitis.zip` e `outro.zip` estão na pasta partilhada indicada na [secção 3.1 do README](../../README.md#31-preparar-os-ficheiros-e-o-ambiente).

Fora do Colab, os notebooks procuram a pasta que contém `data/fieldvitis/` e `data/splits.json`. Para os executar a partir desta pasta, extrair as imagens para `estudo/treino_cnn/data/fieldvitis/`, com uma subpasta por classe. A pasta das imagens e os resultados (`runs/`) ficam fora do Git. O `requirements.txt` instala `tensorflow[and-cuda]`, que exige Linux com GPU NVIDIA. O ViT-B/16 precisa também de `keras-hub`.

Os notebooks foram copiados sem alterações e não foram executados de novo nesta integração. As saídas guardadas são as da execução original.

## Licenças das imagens

As saídas dos notebooks incluem grelhas de amostras das imagens.

- **FieldVitis v2:** licença CC BY 4.0.
- **Imagens da classe `Outro`:** licenças MIT, CC BY-SA 4.0 e CC BY 2.0, com a fonte e a licença de cada imagem em `data/outro_fontes.csv`.
