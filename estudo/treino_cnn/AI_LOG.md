# AI LOG: Classificação da folha (CNN e ViT)

**Projeto:** P2, Tema F (assistente de doenças da vinha) · **Membro:** João Pires (al81351)

| Data | Ferramenta | Pedido (resumo do prompt) | O que foi aceite / alterado | Como verifiquei |
|------|------------|---------------------------|-----------------------------|-----------------|
| 26/10 | Claude | Notebook de treino da ResNet50 e da EfficientNet-B0 com o `splits.json` do grupo | Aceite: treino em 2 fases (cabeça e fine-tuning), pesos por classe, augmentation e 3 seeds | 0 imagens em falta nas 3 seeds; 6 modelos e 12 CSV de previsões gerados |
| 26/10 | Claude | Análise do resultado fraco da EfficientNet-B0 | O primeiro diagnóstico da IA (learning rate baixo) estava errado. A causa era a BatchNorm, que não ficava congelada no fine-tuning; corrigido | Nos logs, a accuracy de treino caía de 0.84 para 0.51 no início da fase 2. Após a correção, accuracy val média da EfficientNet 0.83 → 0.93 e da ResNet50 0.94 → 0.97 |
| 07/11 | Claude | Treino de 4 modelos com early stopping no Macro-F1 | Alterado: a IA tinha simplificado para `val_loss`, o que não cumpria o protocolo; passou a Macro-F1 de validação | `val_macro_f1` visível em cada época dos logs |
| 17/11 | Claude | Reservar cerca de 50 imagens intocáveis para testar a app | Aceite a versão simples: 9% de cada classe, com seed fixa, antes dos splits (rejeitada uma versão mais complexa) | Verificação anti-fuga: 50 imagens fora de treino, validação e teste nas 3 seeds |
| 22/11 | Claude | Classe "Outro", para rejeitar imagens que não são folhas de videira (sugestão do professor) | Aceite: 60 folhas de feijão (beans), 50 flores (tf_flowers) e 50 cães e gatos (Oxford-IIIT Pet), do Hugging Face, com as licenças em outro_fontes.csv | Contagens 39/200/158/158/160; holdout passou a 64 imagens; a ResNet50 rejeitou 100% das imagens "Outro" na validação |
| 22/11 | Claude | Trocar uma CNN por um Vision Transformer (sugestão do professor) | Aceite o ViT-B/16 no lugar da EfficientNet-B0, a pior no teste (0.864 vs 0.875 da ConvNeXt). A IA escreveu no notebook que era a pior na validação, o que está errado: aí a pior era a ConvNeXt (0.897 vs 0.919) | Macro-F1 dos 4 modelos comparado nos logs do treino |
| 22/11 | Claude | Análise do primeiro treino com 5 classes | Resultado rejeitado: o treino tinha usado o `splits.json` antigo, com 4 classes. Acrescentada uma verificação que para o notebook se faltar a classe "Outro" | A taxa de rejeição da classe "Outro" dava `nan`; na nova corrida, 454/98/99 imagens por seed e 5 classes |
| 22/11 | Claude | Comparar formas de passar as imagens a 224×224 | Escolhido o padding, em vez de esticar ou recortar; aplicado no treino e no `predict.py` | Comparação visual das 3 opções; Grad-CAM em alguns exemplos com o calor sobretudo nas folhas (indício, não prova) |
| 22/11 | Claude | Escolha do modelo e do limiar de confiança para a app | ResNet50 (seed 1), apesar de o ViT ter média superior: diferença menor do que o desvio padrão, mais estável e 3.6× mais pequena. Limiar de 0.58 | Macro-F1 val: ResNet50 0.959 ± 0.012, ViT 0.968 ± 0.034. O limiar aceita 93.4% das folhas de validação |
| 22/11 | Claude | Explicação do mau resultado da ConvNeXt-Tiny (Macro-F1 val 0.632) | Aceite só como hipótese: a receita comum não se adequa a este modelo. Não foi testada | Logs: até 97% de accuracy no treino e cerca de 74% na validação |

**Limitações:** A ResNet50 e o limiar foram escolhidos na validação. O padding foi escolhido por comparação visual, sem treinar com as alternativas. Não foram testadas resoluções acima de 224×224.
