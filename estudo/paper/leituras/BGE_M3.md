# Como encontrar a passagem certa quando as palavras mudam?

Chen et al. (2024). [M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation](https://aclanthology.org/2024.findings-acl.137/).  
Findings of ACL 2024 · tabela 1

Uma pergunta sobre «arrancar videiras» pode ter resposta numa passagem sobre «arranque de plantas». Para aproximar formulações diferentes, o BGE-M3 representa o sentido do texto por um vetor, uma lista de números que permite comparar passagens. Também pode dar peso a palavras específicas e comparar várias partes de uma pergunta com várias partes do documento.

No conjunto multilingue MIRACL, os autores medem a qualidade da ordenação dos dez primeiros resultados com o nDCG@10. Esta medida dá mais valor a encontrar uma passagem relevante perto do início. A média passa de 69,2 pontos com um vetor por texto para 71,5 ao combinar os três modos de pesquisa. O ganho depende da coleção e da forma de combinar os resultados.

## No Assistente da Vinha

O grupo usou a representação semântica do BGE-M3 em conjunto com a pesquisa por palavras do BM25. Um segundo modelo reordenou dez candidatos e reteve cinco. Na Q029, a página certa não apareceu entre as cinco passagens finais. Já na Q019 ficou em primeiro lugar, mas a pontuação de 0,74 levou à recusa.

*P2-D5-G2 · Secções 3 e 5.2 · tabelas 3 e 4*
