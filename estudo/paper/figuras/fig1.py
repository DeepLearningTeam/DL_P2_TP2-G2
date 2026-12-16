"""Figura 1: pipeline do assistente (desenho vetorial, sem dados)."""
from .comum import AZUL, GRELHA, LARANJA, SUAVE, TINTA, argumentos, gravar, plt

args = argumentos(__doc__).parse_args()
fig, ax = plt.subplots(figsize=(10.4, 4.1))
ax.set(xlim=(-1, 105), ylim=(0, 41))
ax.axis("off")


def caixa(x, y, titulo, detalhe="", largura=17, altura=8, borda=GRELHA):
    ax.add_patch(plt.matplotlib.patches.FancyBboxPatch(
        (x, y), largura, altura, boxstyle="round,pad=0,rounding_size=1.2", facecolor="white", edgecolor=borda, linewidth=1.5))
    ax.text(x + largura / 2, y + altura / 2 + (1.5 if detalhe else 0), titulo, ha="center", va="center", fontsize=8.5, fontweight="bold")
    if detalhe:
        ax.text(x + largura / 2, y + altura / 2 - 1.5, detalhe, ha="center", va="center", fontsize=7, color=SUAVE)


def seta(*pontos, texto="", pos=None):
    for a, b in zip(pontos[:-2], pontos[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=SUAVE, linewidth=1.2, solid_capstyle="round")
    ax.annotate("", xy=pontos[-1], xytext=pontos[-2],
                arrowprops={"arrowstyle": "-|>", "color": SUAVE, "linewidth": 1.2, "shrinkA": 0, "shrinkB": 0})
    if texto:
        ax.text(*pos, texto, fontsize=7, color=SUAVE, ha="center", va="center")


caixa(0, 28, "Fotografia", "opcional", largura=13)
caixa(0, 8, "Pergunta", "em português", largura=13)
caixa(19, 28, "CNN ou VLM", "ResNet50 ou Qwen2.5-VL", largura=19, borda=LARANJA)
caixa(19, 8, "Pesquisa híbrida", "BGE-M3 + BM25, RRF", largura=19, borda=AZUL)
caixa(44, 8, "Reranker", "5 passagens", largura=14, borda=AZUL)
caixa(64, 8, "Corte ≥ 0,80?", "melhor passagem", largura=15, borda=AZUL)
caixa(62, 28, "Geração", "Qwen3 ou Qwen2.5-VL", largura=19, borda=TINTA)
caixa(87, 28, "Resposta", "com citações", largura=17, borda=TINTA)
caixa(87, 8, "Recusa", "sem fonte suficiente", largura=17, borda=TINTA)
seta((13, 32), (19, 32))
seta((13, 12), (19, 12))
seta((38, 12), (44, 12))
seta((58, 12), (64, 12))
seta((38, 32), (62, 32), texto="hipótese visual", pos=(50, 33.4))
seta((28.5, 28), (28.5, 16), texto="nome da\nhipótese", pos=(33.4, 22))
seta((71.5, 16), (71.5, 28), texto="sim", pos=(73.8, 22))
seta((79, 12), (87, 12), texto="não", pos=(83, 13.4))
seta((81, 32), (87, 32))
ax.text(0, 2.2, "Nos modos sem RAG, a pergunta segue diretamente para a geração, sem pesquisa nem citações.\n"
        "Uma imagem que não é reconhecida como folha de videira é rejeitada antes da resposta.\n"
        "Nos modos VLM, a geração recebe também a fotografia. A geração também pode recusar, se não encontrar resposta nas passagens.", fontsize=7, color=SUAVE, va="center")
gravar(fig, args.destino, "fig1_pipeline", formatos=("svg", "pdf", "png"))
