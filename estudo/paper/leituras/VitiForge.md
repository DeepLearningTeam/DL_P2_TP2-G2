# O que muda quando a folha é fotografada na vinha?

Farinati Leite et al. (2025a). [VitiForge: a new procedural pipeline approach for grapevine disease identification under data scarcity](https://doi.org/10.3389/fpls.2025.1706973).  
Frontiers in Plant Science · tabela 1 e secção 4.2 · [FieldVitis v2 no Zenodo](https://zenodo.org/records/17307846)

As doenças mais raras são também as mais difíceis de representar com fotografias suficientes para o treino. Os autores estudam se é possível compensar essa falta gerando folhas em computador. O VitiForge permite variar o aspeto das lesões e as condições da imagem. A equipa parte de um treino só com fotografias reais. Depois repete a experiência acrescentando imagens sintéticas, geradas pelo VitiForge ou por uma rede neuronal.

Os autores treinam os classificadores com imagens provenientes do PlantVillage e testam-nos também no FieldVitis, onde variam a iluminação e o fundo. O melhor Macro-F1 neste último conjunto ronda 0,57. Foi obtido pela MobileNetV2 com imagens do VitiForge e metade dos dados reais de treino. O Macro-F1 dá o mesmo peso a cada classe, pelo que as doenças raras também contam para a média.

## No Assistente da Vinha

No nosso trabalho, a ResNet50 atingiu 0,92 nas 50 folhas reservadas. Os protocolos diferem num ponto importante. O nosso treino já inclui 352 folhas do FieldVitis. No artigo, o FieldVitis serve para avaliar a passagem de imagens de laboratório para imagens de campo.

*P2-D5-G2 · Secções 2 e 5.1 · tabelas 1 e 2*
