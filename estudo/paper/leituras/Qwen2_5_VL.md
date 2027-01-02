# O que conta como erro ao classificar uma folha?

Bai et al. (2025). [Qwen2.5-VL Technical Report](https://arxiv.org/abs/2502.13923).  
arXiv 2502.13923 · figura 1 e tabelas 1 e 3

O Qwen2.5-VL combina um componente que representa a imagem com um modelo de linguagem que gera a resposta. A resolução pode variar de fotografia para fotografia. O modelo usa a informação visual em conjunto com a instrução recebida, o que permite pedir uma descrição e uma classificação numa única interação.

Os autores apresentam versões de diferentes dimensões. Na validação do MMMU, um conjunto de perguntas universitárias que combinam texto e imagem, a versão 3B obtém 53,1 pontos e a de 7B obtém 58,6. É importante identificar a versão usada ao citar o artigo. Estas tarefas também deixam por medir a capacidade de distinguir sintomas parecidos em folhas de videira.

## No Assistente da Vinha

O grupo pediu à versão 3B, sem afinação, que descrevesse a folha, escolhesse uma classe e indicasse a confiança. O modelo não respeitou o formato pedido em 31 das 50 folhas reservadas. Entre elas estavam as 14 folhas saudáveis.

*P2-D5-G2 · Secções 3 e 5.1 · tabela 2*
