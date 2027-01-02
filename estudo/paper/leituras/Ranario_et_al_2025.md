# Quanto pesa a forma de fazer a pergunta?

Ranario et al. (2025) · versão 4 de 30 de novembro de 2026. [Open-weight vision-language models remain unreliable for agricultural image understanding across 372 datasets](https://arxiv.org/html/2512.15977v4).  
arXiv 2512.15977v4 · tabela 1 e secções 4.1 e 4.2

Os autores avaliam oito modelos de visão e linguagem com pesos públicos em 372 conjuntos de dados agrícolas. Na classificação, apresentam as mesmas imagens em perguntas abertas e de escolha múltipla. Também variam a origem das opções erradas. Uma classe que pertence a outra cultura pode ser fácil de excluir mesmo quando o modelo tem dificuldade em reconhecer a doença.

Ao substituir as opções de outros conjuntos por uma pergunta aberta, a proporção de acertos diminuiu entre 12,0 e 27,7 pontos percentuais, consoante o modelo. Um YOLO11 treinado com dez imagens rotuladas por classe acertou na primeira escolha em 77,3 % dos casos de classificação. A melhor pontuação dos modelos de visão e linguagem na modalidade com opções de outros conjuntos foi de 54,9 %.

## No Assistente da Vinha

A tabela 1 do artigo não inclui o Qwen2.5-VL de três mil milhões de parâmetros usado pelo grupo. Ainda assim, podemos testar o efeito do formato na validação. Uma instrução pediria apenas a classe. A outra manteria os pedidos de descrição e de confiança. As imagens e as opções teriam de ser as mesmas.

*P2-D5-G2 · Secções 5.1 e 6 · tabela 2 e figura 2*
