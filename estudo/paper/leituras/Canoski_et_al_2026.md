# O que acontece ao mudar de vinha?

Canoski et al. (2026). [A Dataset-Centric Benchmark of Deep Learning Methods for Grape Leaf Disease Classification and Detection](https://arxiv.org/abs/2608.20608).  
arXiv 2608.20608 · tabela 10

Os autores separam tarefas que muitas vezes aparecem sob o mesmo nome. Classificar uma fotografia inteira é diferente de identificar a doença numa região já recortada ou de encontrar a lesão na imagem. Também verificam se há fotografias repetidas entre conjuntos publicados com nomes diferentes. Essa sobreposição pode dar uma impressão demasiado favorável do desempenho em dados novos.

Na tabela 10, o classificador Swin-Tiny é treinado num conjunto e aplicado a outro sem nova afinação. Em várias transferências entre coleções de imagens controladas ou derivadas, a proporção de acertos aproxima-se de 100 %. Quando o destino é o GVLiD, com imagens recolhidas no campo, os valores das transferências a partir dessas coleções ficam entre 16,67 % e 32,18 %. Manter os nomes das doenças deixa por resolver as diferenças nas fotografias.

## No Assistente da Vinha

O FieldVitis não identifica a planta nem o local de cada fotografia. A divisão do grupo mantém as proporções das classes e exclui duplicados exatos, mas duas fotografias da mesma videira podem ficar em conjuntos distintos. As 50 folhas reservadas permitem avaliar imagens que ficaram fora da afinação. Para investigar o desempenho noutra vinha, seria preciso conhecer a origem das fotografias e reservar explorações inteiras.

*P2-D5-G2 · Secções 2 e 6 · divisão das imagens e limitações*
