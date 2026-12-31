"""Figura 6: calibração da CNN e do VLM nas folhas aceites, com o ECE da tabela 1."""
from .comum import EXECUCOES_IMAGEM, MODELOS, SPLITS, SUAVE, argumentos, aviso, carregar, gravar, metricas, plt

p = argumentos(__doc__)
p.add_argument("--imagem", nargs="+", default=EXECUCOES_IMAGEM, help="Execuções de classificação, uma por linha da figura.")
args = p.parse_args()
execucoes = [carregar(nome)[1] for nome in args.imagem]
fig, eixos = plt.subplots(len(execucoes), len(MODELOS), figsize=(3.6 * len(MODELOS), 3.75 * len(execucoes)), squeeze=False,
                          gridspec_kw={"hspace": 0.42, "wspace": 0.2})
dados = []
for linha, nome_execucao, itens in zip(eixos, args.imagem, execucoes):
    for ax, (modo, (nome, cor)) in zip(linha, MODELOS.items()):
        grupo = [i for i in itens if i["modo"] == modo]
        if not grupo:
            ax.axis("off")
            continue
        ece = metricas.valores_imagem(grupo)["ece_aceites"]
        bins = [b for b in metricas.calibracao_imagem(grupo) if b["n"]]
        ax.plot([0, 1], [0, 1], color=SUAVE, linewidth=1.5, dashes=(6, 4), zorder=1)
        ax.plot([b["confianca_media"] for b in bins], [b["acuracia"] for b in bins], "o", color=cor, markersize=9,
                markeredgecolor="white", markeredgewidth=1.5, clip_on=False, zorder=3)
        for indice, b in enumerate(bins):
            # Etiquetas alternadas por baixo e por cima; junto ao topo não há espaço por cima e alterna a distância.
            topo = b["acuracia"] > 0.85
            distancia = 20 if topo and indice % 2 else 9
            acima = b["acuracia"] < 0.15 or (indice % 2 == 1 and not topo)
            ax.annotate(f"n = {b['n']}", (b["confianca_media"], b["acuracia"]), xytext=(0, distancia if acima else -distancia),
                        textcoords="offset points", ha="center", va="bottom" if acima else "top", fontsize=7, color=SUAVE, zorder=2,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8})
            dados.append({"execucao": nome_execucao, "split": grupo[0]["split"], "modelo": modo, **b, "ece": ece})
        ax.text(0.04, 0.12, "calibração perfeita", fontsize=7, color=SUAVE, rotation=45, rotation_mode="anchor", transform_rotates_text=True)
        valor = f"{ece:.3f}".replace(".", ",") if ece is not None else "não aplicável"
        ax.set(xlim=(0, 1), ylim=(-0.03, 1.03), aspect="equal", xlabel="Confiança média", ylabel="Proporção de acertos",
               title=f"{nome}, {SPLITS[grupo[0]['split']]}\nECE = {valor}")
        for eixo in (ax.xaxis, ax.yaxis):
            eixo.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
        ax.tick_params(length=0)
fig.text(0.125, 0.11 - 0.14 / len(execucoes), "Dez intervalos de confiança; n = folhas aceites em cada um. A confiança do VLM é declarada pelo modelo.",
         fontsize=6.8, color=SUAVE, va="top")
gravar(fig, args.destino, "fig6_calibracao", aviso([i for itens in execucoes for i in itens]), dados=dados)
