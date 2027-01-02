# De onde vem a informação usada na resposta?

Lewis et al. (2020). [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html).  
NeurIPS 2020 · secção 2 e tabela 1

Os autores combinam a informação que o modelo aprendeu durante o treino com uma coleção de passagens da Wikipédia que pode ser consultada a cada pergunta. Esta combinação é a ideia central da geração com recuperação de informação, ou RAG. Uma vantagem prática é poder atualizar a coleção sem voltar a treinar o gerador.

O artigo compara duas formas de usar as passagens recuperadas. No RAG-Sequence, cada passagem contribui para a probabilidade da resposta completa. No RAG-Token, essa contribuição pode mudar a cada unidade de texto gerada. No teste Natural Questions, as duas variantes obtêm respetivamente 44,5 % e 44,1 % de correspondências exatas com as respostas de referência. Esta medida avalia o texto produzido, sem verificar a origem de cada afirmação.

## No Assistente da Vinha

Na vinha, quando a pesquisa passa o limiar, a aplicação envia cinco passagens ao Qwen3 e pede uma citação por afirmação. A Q042 ilustra o limite desta estratégia. O sistema encontrou uma circular sobre a cigarrinha e usou as datas do segundo tratamento para responder a uma pergunta sobre o primeiro. A citação permite localizar o erro.

*P2-D5-G2 · Secções 3, 5.2 e 6 · tabelas 3 e 4*
