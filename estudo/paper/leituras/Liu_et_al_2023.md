# Uma citação por frase chega para verificar a resposta?

Liu, Zhang e Liang (2023). [Evaluating Verifiability in Generative Search Engines](https://aclanthology.org/2023.findings-emnlp.467/).  
Findings of EMNLP 2023 · figura 2 e secção 4.2

Os autores pediram a avaliadores humanos que verificassem as respostas de quatro motores de pesquisa generativos. Para medir a cobertura, partiram das frases e verificaram se as fontes citadas sustentavam toda a informação. Para medir a precisão, partiram de cada citação e avaliaram se esta sustentava a frase a que estava associada.

Em média, 51,5 % das frases estavam totalmente sustentadas pelas citações e 74,5 % das citações sustentavam a frase associada. Os denominadores ajudam a perceber a diferença. Uma resposta com várias frases sem fonte e uma única citação correta pode ter uma cobertura baixa e uma precisão elevada.

## No Assistente da Vinha

Na Q012, a resposta atribuiu aos diapositivos do ISA fatores que estavam no caderno da ADVID. Encontrar esses fatores noutro documento não valida a atribuição. Já na Q028, as fontes sustentavam os fatores individualmente, mas a resposta misturava doenças. O primeiro caso mostra por que se deve abrir a página indicada. O segundo explica por que o grupo avaliou também a correção da resposta completa. A nossa unidade de fidelidade é a afirmação, que pode ser mais curta do que uma frase.

*P2-D5-G2 · Secção 5.3 · tabela 5, Q012 e Q028*
