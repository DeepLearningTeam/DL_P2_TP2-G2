"""Figura 2: as mesmas perguntas sem RAG e com RAG, com a anotação de cada afirmação."""
import sys
import textwrap

from .comum import CONDICOES, EXECUCAO_TEXTO, GRELHA, SUAVE, argumentos, aviso, carregar, consenso, gravar, metricas, plt

p = argumentos(__doc__)
p.add_argument("--texto", default=EXECUCAO_TEXTO, help="Execução de texto.")
p.add_argument("--perguntas", nargs="+", help="IDs a mostrar. Por omissão, as duas primeiras respondidas nos dois modos.")
args = p.parse_args()
_, itens = carregar(args.texto)
linhas = consenso(args.texto, itens, args.anotacoes)
if not linhas:
    sys.exit("A figura 2 precisa da anotação.")
por_resposta = metricas.agrupar(linhas, lambda r: r["chave_resposta"])
modos = ("llm_cnn", "llm_cnn_rag")
# Temperatura 0 e primeira repetição, para a escolha não depender do resultado.
respostas = {(i["referencia"]["id"], i["modo"]): i for i in itens
             if i["modo"] in modos and i["temperatura"] == 0 and i["repeticao"] == 1}
ids = args.perguntas or [q for q in sorted({q for q, _ in respostas})
                         if respostas[q, modos[0]]["referencia"]["expected_action"] == "responder"
                         and all(respostas[q, m]["estado"] == "resposta" for m in modos)][:2]
if not ids or any((q, m) not in respostas for q in ids for m in modos):
    sys.exit("Não há perguntas com resposta nos dois modos, ou um dos IDs não existe nesta execução.")

MARCAS = {"S": ("✓", "#008a17", "suportada"), "parcial": ("~", "#9a6700", "parcialmente suportada"),
          "N": ("✗", "#b3261e", "não suportada")}
LARGURA = 62


def bloco(item):
    """Lista de (marca, linhas de texto, nota) por afirmação."""
    if item["estado"] != "resposta":
        return [(("–", SUAVE, ""), textwrap.wrap(f"Sem resposta ({item['estado']}).", LARGURA), "")]
    saida = []
    for r in por_resposta.get(item["chave"], []):
        marca = MARCAS.get(r["suportada"], ("?", SUAVE, "por anotar"))
        fontes = ", ".join("{}, p. {}".format(*f.split(":")) if f.count(":") == 1 else f for f in r["fonte_citada"].split(" | ") if f)
        saida.append((marca, textwrap.wrap(r["afirmacao"], LARGURA), f"{marca[2]} · {fontes or 'sem fonte citada'}"))
    return saida


blocos = {(q, m): bloco(respostas[q, m]) for q in ids for m in modos}
alturas = [max(sum(len(t) + 1.9 for _, t, _ in blocos[q, m]) for m in modos) + 4.6 for q in ids]
fig, eixos = plt.subplots(len(ids), 1, figsize=(10.6, sum(alturas) * 0.185), gridspec_kw={"height_ratios": alturas, "hspace": 0.04}, squeeze=False)
for ax, q, altura in zip(eixos[:, 0], ids, alturas):
    ax.set(xlim=(0, 2), ylim=(altura, 0))
    ax.axis("off")
    titulo = f"{q} · {respostas[q, modos[0]]['referencia']['pergunta']}"
    ax.text(0, 0.9, titulo, fontsize=min(9, 9 * 100 / len(titulo)), fontweight="bold", va="center")
    for coluna, m in enumerate(modos):
        rotulo, cor = CONDICOES[m]
        ax.plot([coluna + 0.005, coluna + 0.035], [2.7, 2.7], color=cor, linewidth=4, solid_capstyle="butt")
        corretas = metricas.decisoes_correcao({respostas[q, m]["chave"]: por_resposta.get(respostas[q, m]["chave"], [])})
        nota = {"S": " · resposta correta", "N": " · resposta incorreta ou incompleta"}.get(corretas[0] if corretas else "", "")
        ax.text(coluna + 0.05, 2.7, rotulo, fontsize=8.5, fontweight="bold", va="center")
        ax.text(coluna + 0.31, 2.7, nota.lstrip(" ·"), fontsize=7.5, color=SUAVE, va="center")
        y = 4.2
        for (simbolo, tinta, _), texto, rodape in blocos[q, m]:
            ax.text(coluna + 0.02, y, simbolo, color=tinta, fontsize=11, fontweight="bold", va="center", ha="center")
            for i, linha in enumerate(texto):
                ax.text(coluna + 0.05, y + i, linha, fontsize=7.8, va="center")
            ax.text(coluna + 0.05, y + len(texto), rodape, fontsize=6.8, color=SUAVE, va="center")
            y += len(texto) + 1.9
    if q != ids[-1]:
        ax.plot([0, 2], [altura - 0.3] * 2, color=GRELHA, linewidth=1)
eixos[-1, 0].text(0, alturas[-1] + 0.3, "Temperatura 0, primeira repetição. Sem RAG não há citações, pelo que nenhuma afirmação pode contar como suportada.",
         fontsize=7, color=SUAVE, va="top")
gravar(fig, args.destino, "fig2_exemplos", aviso(itens, linhas))
