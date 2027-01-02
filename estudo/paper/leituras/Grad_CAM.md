# O que mostra o mapa de calor da folha?

Selvaraju et al. (2017). [Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization](https://arxiv.org/abs/1610.02391).  
ICCV 2017 · método Grad-CAM e avaliação da localização

O Grad-CAM procura localizar as regiões que contribuíram para a pontuação de uma classe. Para isso, calcula quanto essa pontuação varia quando se alteram as ativações de uma camada convolucional. Usa essa sensibilidade para dar mais peso a alguns mapas de características e combina-os num mapa de calor específico da classe.

Os autores testaram se os mapas ajudavam a localizar objetos em imagens para as quais existiam caixas de referência. Na VGG-16, o Grad-CAM melhorou a localização da primeira previsão face ao método baseado apenas na propagação dos gradientes para a imagem. Como o mapa é calculado a partir de uma representação de baixa resolução, uma zona destacada pode incluir o objeto e parte do que o rodeia.

## No Assistente da Vinha

Na figura 3 do relatório, o mapa da folha de podridão-negra bem classificada cobre lesões e zonas do fundo.

*P2-D5-G2 · Secção 5.1 · figura 3*
