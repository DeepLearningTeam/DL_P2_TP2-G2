"""Figura 3: fidelidade por subgrupo e recusa em função do limiar do reranker."""
from .comum import AZUL, CONDICOES, DOENCAS, EXECUCAO_TEXTO, LARANJA, SUAVE, TIPOS, argumentos, aviso, carregar, consenso, gravar, metricas, plt
from matplotlib.transforms import ScaledTranslation

from src.corpus import ler_corpus

p = argumentos(__doc__)
p.add_argument("--texto", default=EXECUCAO_TEXTO, help="Execução de texto.")
p.add_argument("--temperatura", type=float, default=0.0)
args = p.parse_args()
manifesto, itens = carregar(args.texto)
itens = [i for i in itens if i["temperatura"] == args.temperatura]
LIMIAR = manifesto["parametros"]["configuracoes"]["llm_cnn_rag"]["limiar_reranker"]


def pt(valor, casas=0):
    return f"{valor:.{casas}f}".replace(".", ",")


def fidelidade_subgrupos():
    linhas = consenso(args.texto, carregar(args.texto)[1], args.anotacoes)
    if not linhas:
        print("Só foi desenhada a recusa: a fidelidade precisa da anotação.")
        return
    datas = {doc: fonte["data"][:4] for doc, fonte in ler_corpus().items()}
    refs = {i["referencia"]["id"]: i["referencia"] for i in itens if i["referencia"]["expected_action"] == "responder"}
    doenca = lambda r: DOENCAS.get(r.get("doenca"), (r.get("doenca") or "não indicada").replace("_", " ").capitalize())
    grupos = (
        ("Todas as respondíveis", lambda r: "Total"),
        ("Antiguidade da fonte (subgrupo do protocolo)", lambda r: "De 2025 em diante" if datas[r["doc_id"]] >= "2025" else "Anterior a 2025"),
        ("Tipo de pergunta", lambda r: TIPOS.get(r["tipo"], r["tipo"])),
        ("Doença", doenca),
    )
    modos = ("llm_cnn_rag", "llm_rag_sem_limiar")
    contagens = {}
    for modo in modos:
        validas = [r for r in linhas if r["condicao"] == modo and float(r["temperatura"]) == args.temperatura
                   and r["id_pergunta"] in refs and r["suportada"] in metricas.VALIDAS]
        contagens[modo] = {q: (sum(r["suportada"] == "S" for r in rs), len(rs))
                           for q, rs in metricas.agrupar(validas, lambda r: r["id_pergunta"]).items()}
    dados = []
    for titulo, chave in grupos:
        for nome, perguntas in sorted(metricas.agrupar(refs, lambda q: chave(refs[q])).items()):
            for modo in modos:
                amostra = [contagens[modo][q] for q in sorted(perguntas) if q in contagens[modo]]
                # Com menos de três perguntas, um intervalo por bootstrap não é informativo.
                limites = metricas.intervalo(amostra, metricas.taxa, 1000) if len(amostra) >= 3 else (None, None)
                dados.append({"grupo": titulo, "subgrupo": nome, "condicao": modo, "fidelidade": metricas.taxa(amostra),
                              "ic95_inf": limites[0], "ic95_sup": limites[1], "n_perguntas": len(amostra),
                              "n_afirmacoes": sum(v[1] for v in amostra), "n_respondiveis": len(perguntas)})
    blocos = metricas.agrupar(dados, lambda d: d["grupo"])
    alturas = [len(b) / 2 + 0.9 for b in blocos.values()]
    fig, eixos = plt.subplots(len(blocos), 1, figsize=(7.4, sum(alturas) * 0.42), sharex=True,
                              gridspec_kw={"height_ratios": alturas, "hspace": 0.5})
    for ax, (titulo, bloco) in zip(eixos, blocos.items()):
        nomes = list(dict.fromkeys(d["subgrupo"] for d in bloco))
        for d in bloco:
            y = nomes.index(d["subgrupo"]) + (-0.17 if d["condicao"] == modos[0] else 0.17)
            cor = CONDICOES[d["condicao"]][1]
            if d["fidelidade"] is None:
                ax.text(1, y, "sem respostas", fontsize=6.5, color=SUAVE, va="center")
                continue
            if d["ic95_inf"] is not None:
                ax.plot([100 * d["ic95_inf"], 100 * d["ic95_sup"]], [y, y], color=cor, linewidth=2, solid_capstyle="round")
            ax.plot(100 * d["fidelidade"], y, "o", color=cor, markersize=7, markeredgecolor="white", markeredgewidth=1.2, clip_on=False, zorder=3)
            ax.text(104, y, f"{pt(100 * d['fidelidade'])}%  ({d['n_afirmacoes']} af., {d['n_perguntas']} perg.)", fontsize=6.5, color=SUAVE, va="center")
        ax.set(yticks=range(len(nomes)), ylim=(len(nomes) - 0.45, -0.55), xlim=(0, 100), title=titulo)
        ax.set_yticklabels(nomes)
        ax.grid(axis="y", visible=False)
        ax.tick_params(length=0)
    eixos[-1].set_xlabel("Afirmações suportadas pelas fontes citadas (%)")
    marcas = [plt.Line2D([], [], color=CONDICOES[m][1], marker="o", linewidth=2, markersize=6, label=CONDICOES[m][0]) for m in modos]
    fig.legend(handles=marcas, loc="lower left", ncols=2, fontsize=8, borderaxespad=0, bbox_to_anchor=(0, 1),
               bbox_transform=eixos[0].transAxes + ScaledTranslation(0, 0.32, fig.dpi_scale_trans))
    eixos[-1].text(0, 0, "Barras: IC 95% por bootstrap de perguntas, só com três ou mais perguntas. Sem RAG não figura: a fidelidade é zero por definição.\n"
                   "Só perguntas respondíveis; a tabela 2 inclui também as respostas dadas a perguntas sem resposta nos documentos.",
                   fontsize=6.5, color=SUAVE, va="top", transform=eixos[-1].transAxes + ScaledTranslation(0, -0.55, fig.dpi_scale_trans))
    gravar(fig, args.destino, "fig3a_fidelidade_subgrupos", aviso(itens, linhas), dados=dados)


def recusa_limiar():
    """A condição sem corte já gerou a resposta; aplicar um corte só acrescenta recusas, sem mudar o texto."""
    base = [i for i in itens if i["modo"] == "llm_rag_sem_limiar"]
    melhor = {i["chave"]: max((c["score"] for c in i["recuperadas"][:i["top_k"]]), default=float("-inf")) for i in base}
    acoes = {"recusar": ("Recusa correta (perguntas sem resposta)", AZUL), "responder": ("Recusa indevida (perguntas com resposta)", LARANJA)}
    cortes = [n / 100 for n in range(101)]
    dados, fig_ax = [], plt.subplots(figsize=(7.2, 3.9))
    fig, ax = fig_ax
    for acao, (rotulo, cor) in acoes.items():
        grupo = [i for i in base if i["referencia"]["expected_action"] == acao]
        curva = [100 * sum(melhor[i["chave"]] < c or i["estado"] == "recusa" for i in grupo) / len(grupo) for c in cortes]
        obs = [i for i in itens if i["modo"] == "llm_cnn_rag" and i["referencia"]["expected_action"] == acao]
        observado = 100 * sum(i["estado"] == "recusa" for i in obs) / len(obs)
        n = len({i["referencia"]["id"] for i in grupo})
        ax.plot(cortes, curva, color=cor, linewidth=2, drawstyle="steps-post", label=f"{rotulo}, n = {n}")
        ax.plot(LIMIAR, observado, "o", color=cor, markersize=8, markeredgecolor="white", markeredgewidth=1.5, zorder=4)
        ax.annotate(f"{pt(observado, 1)}%", (LIMIAR, observado), xytext=(-8, 8), textcoords="offset points", fontsize=8, ha="right")
        dados += [{"acao_esperada": acao, "limiar": c, "recusa_simulada_pct": v, "recusa_observada_no_corte_pct": observado if c == LIMIAR else ""}
                  for c, v in zip(cortes, curva)]
    ax.axvline(LIMIAR, color=SUAVE, linewidth=1.5, dashes=(6, 4), zorder=1)
    ax.text(LIMIAR + 0.01, 103, f"corte fixado: {pt(LIMIAR, 2)}", fontsize=7.5, color=SUAVE, va="bottom", ha="center")
    ax.set(xlim=(0, 1), ylim=(-2, 102), xlabel="Limiar do reranker", ylabel="Perguntas recusadas (%)")
    ax.xaxis.set_major_formatter(lambda v, _: pt(v, 1))
    ax.tick_params(length=0)
    fig.legend(loc="upper left", bbox_to_anchor=(0.11, 1.07), fontsize=8)
    fig.text(0.125, -0.03, "Linhas: simulação a partir da condição sem corte. Pontos: resultado observado na condição com corte.\n"
             "Análise descritiva: o limiar foi escolhido na validação e não é ajustado com estes dados.", fontsize=6.5, color=SUAVE, va="top")
    fig.subplots_adjust(top=0.86)
    gravar(fig, args.destino, "fig3b_recusa_limiar", aviso(itens), dados=dados)


recusa_limiar()
fidelidade_subgrupos()
