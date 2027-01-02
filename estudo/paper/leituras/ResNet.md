# Porque é que acrescentar camadas pode piorar o treino?

He, Zhang, Ren e Sun (2016). [Deep Residual Learning for Image Recognition](https://arxiv.org/abs/1512.03385).  
CVPR 2016 · secção 3 e tabela 2

Acrescentar camadas a uma rede pode aumentar o erro de treino. Como o problema já aparece nas imagens usadas para aprender, explicá-lo apenas pela falta de generalização seria insuficiente. Os autores propõem ligações que levam a entrada de um bloco diretamente até à saída, onde se soma a transformação aprendida pelas camadas intermédias.

Com essa ligação, um bloco que deva preservar a informação recebida pode aprender uma correção próxima de zero. Na validação do ImageNet, a rede convencional de 34 camadas teve 28,54 % de erro na primeira previsão. A versão residual de igual profundidade reduziu o erro para 25,03 %. A experiência isola a importância das ligações ao comparar redes com a mesma profundidade.

## No Assistente da Vinha

Na vinha, o grupo partiu de uma ResNet50 já treinada no ImageNet. Primeiro adaptou a camada final às cinco saídas e depois afinou toda a rede. Na validação, o ViT teve uma média de Macro-F1 ligeiramente superior, mas variou mais entre treinos e tinha mais parâmetros. A decisão de usar a ResNet50 dependeu destes resultados locais. A experiência do artigo com 34 camadas ajuda a explicar a arquitetura escolhida.

*P2-D5-G2 · Secção 3 · escolha e afinação da ResNet50*
