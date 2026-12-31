# Modelo CNN

O modelo necessário é a versão de cinco classes de `resnet50_seed1.keras` (CNN v2), publicada na Release [`modelo-cnn-v2`](https://github.com/DeepLearningTeam/Assistente-de-doen-as-da-vinha/releases/tag/modelo-cnn-v2). Instalar e confirmar o hash conforme as [instruções de setup](../../README.md#32-modelo-da-cnn). O destino é:

```text
data/modelo_keras_cnn/resnet50_seed1.keras
```

SHA-256: `385083d14e04fb23a4bfde46737eae4e06d5f4e9ff731ee36ba5779f946c7d8e`. Os pesos instalados ficam fora do Git.

O caminho, a seed de treino e as classes estão em `configs/cnn.yaml`. A inferência é implementada em `src/cnn_resnet.py`, com pré-processamento e ordem de classes descritos no [protocolo](../../PROTOCOLO.md). O código de treino está em [`estudo/treino_cnn/`](../../estudo/treino_cnn/README.md).

A CNN só é carregada quando há fotografia num modo LLM. O avaliador verifica o hash dos pesos e a correspondência com as partições. Os pesos disponíveis correspondem à seed de treino 1. Reiniciar a aplicação após substituir o modelo.
