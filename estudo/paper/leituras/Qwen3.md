# Porque se manteve o mesmo modelo nas três condições?

Yang et al. (2025). [Qwen3 Technical Report](https://arxiv.org/abs/2505.09388).  
arXiv 2505.09388 · tabelas 1 e 8

A família Qwen3 inclui modelos de diferentes dimensões e permite alternar entre a geração direta de uma resposta e um modo que dedica mais processamento ao raciocínio. O relatório técnico descreve o treino multilingue e distingue o desempenho dos modelos de base do desempenho depois da adaptação para seguir instruções.

A tabela 8 ilustra a importância de identificar o modelo exato. No MMLU, um conjunto de perguntas de escolha múltipla sobre várias disciplinas, o Qwen3-1.7B de base obteve 62,63 pontos e o Qwen2.5-1.5B de base obteve 60,90. Essa comparação diz pouco sobre a capacidade de citar uma página ou de recusar uma pergunta sobre a vinha quando falta informação.

## No Assistente da Vinha

O grupo manteve o Qwen3-1.7B nas condições sem pesquisa, com pesquisa e com pesquisa e limiar de recusa. Assim, ao comparar as duas últimas, a diferença no protocolo é a aplicação do limiar de 0,80. Com a temperatura a zero, a recusa correta subiu de 33 % para 67 %, enquanto a recusa indevida passou de 13 % para 33 %. O limiar evitou algumas respostas arriscadas, mas também bloqueou perguntas com documentação suficiente.

*P2-D5-G2 · Secções 3, 5.2 e 6 · tabela 3*
