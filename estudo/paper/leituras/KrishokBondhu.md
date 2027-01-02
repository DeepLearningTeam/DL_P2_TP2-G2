# Como avaliar o aconselhamento agrícola por telefone?

Ameen et al. (2025) · versão 2 de 2026. [KrishokBondhu: A Retrieval-Augmented Voice-Based Agricultural Advisory Call Center for Bengali Farmers](https://arxiv.org/abs/2510.18355).  
arXiv 2510.18355v2 · secções III e IV e figura 4

O KrishokBondhu permite a um agricultor colocar uma pergunta em bengali por telefone. O sistema transcreve a chamada, procura passagens em manuais agrícolas e usa o modelo Gemma 3 de quatro mil milhões de parâmetros para redigir uma resposta. O agricultor ouve a resposta na mesma língua. Uma parte do trabalho consiste em extrair o texto de documentos digitalizados para que seja possível pesquisá-lo.

No estudo piloto, especialistas agrícolas classificaram 72,7 % das respostas na categoria de qualidade mais elevada. Consideraram a exatidão, a pertinência e a utilidade do conselho. Os autores associam parte das respostas fracas a assuntos pouco representados nos documentos ou a informação recente que ainda faltava incorporar.

## No Assistente da Vinha

A Q044 do Assistente da Vinha mostra como uma lacuna destas pode passar despercebida. A passagem encontrada recomenda o arranque das videiras, mas a pergunta pede o modo de as destruir. A passagem obteve 0,94 na reordenação, embora omitisse a instrução pedida. Neste caso, a resposta útil seria reconhecer a lacuna.

*P2-D5-G2 · Secções 5.2 e 7 · tabela 4, Q044*
