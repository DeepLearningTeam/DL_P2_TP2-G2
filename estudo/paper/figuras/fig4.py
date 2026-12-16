"""Figura 4: folhas de podridão-negra com Grad-CAM da CNN e leitura do VLM."""
import sys
import textwrap

from PIL import Image

from .comum import CLASSES, EXECUCOES_IMAGEM, SPLITS, SUAVE, argumentos, aviso, carregar, gravar, metricas, plt
from estudo import PASTA_IMAGENS
from src.imagem import descodificar_imagem

p = argumentos(__doc__)
p.add_argument("--imagem", nargs="+", default=EXECUCOES_IMAGEM, help="Execuções de classificação com a CNN e o VLM.")
p.add_argument("--maximo", type=int, default=4)
args = p.parse_args()
itens = [i for nome in args.imagem for i in carregar(nome)[1] if i["classe_ref"] == "black_rot"]
pares = {}
for i in itens:
    pares.setdefault(i["imagem"], {})[i["modo"]] = i
pares = {k: v for k, v in pares.items() if {"cnn", "vlm"} <= v.keys()}
if not pares:
    sys.exit("Não há folhas de podridão-negra analisadas pela CNN e pelo VLM nestas execuções.")
# Primeiro os erros da CNN e depois os acertos, por ordem do nome do ficheiro.
escolhidas = sorted(pares, key=lambda k: (metricas.acertou(pares[k]["cnn"]), k))[:args.maximo]
ESTADOS = {"rejeitada": "imagem rejeitada", "incerta": "sem classe (confiança baixa)", "erro_formato": "falha de formato"}


def leitura(item):
    visual = item.get("visual") or {}
    classe = metricas.previsao(item)
    saida = CLASSES[classe] if classe else ESTADOS.get(item["estado"], item["estado"])
    confianca = visual.get("confianca")
    detalhe = f" ({confianca:.2f})".replace(".", ",") if classe and confianca is not None else ""
    return f"{'✓' if metricas.acertou(item) else '✗'} {saida}{detalhe}"


fig, eixos = plt.subplots(len(escolhidas), 3, figsize=(8.6, 2.45 * len(escolhidas)), squeeze=False,
                          gridspec_kw={"width_ratios": [1, 1, 1.35], "wspace": 0.06, "hspace": 0.36})
dados = []
for linha, nome in zip(eixos, escolhidas):
    cnn, vlm = pares[nome]["cnn"], pares[nome]["vlm"]
    for ax in linha:
        ax.axis("off")
        ax.set_anchor("W")
    with Image.open(PASTA_IMAGENS / nome) as foto:
        linha[0].imshow(foto.convert("RGB"))
    linha[0].set_title(f"{nome.split('/')[-1]}\n{SPLITS[cnn['split']]}", fontsize=7.5, fontweight="normal")
    mapa = (cnn.get("visual") or {}).get("mapa_atencao")
    if mapa:
        linha[1].imshow(descodificar_imagem(mapa))
    else:
        linha[1].text(0.5, 0.5, "Sem mapa:\na CNN não aceitou\na imagem", ha="center", va="center", fontsize=8, color=SUAVE)
    linha[1].set_title(f"CNN e Grad-CAM\n{leitura(cnn)}", fontsize=8)
    descricao = (vlm.get("visual") or {}).get("descricao") or "Sem descrição."
    linha[2].set_title(f"VLM\n{leitura(vlm)}", fontsize=8)
    linha[2].text(0.0, 0.97, "\n".join(textwrap.wrap(descricao, 46)), va="top", fontsize=7.8, transform=linha[2].transAxes, linespacing=1.35)
    dados.append({"imagem": nome, "split": cnn["split"], "cnn": leitura(cnn), "vlm": leitura(vlm), "descricao_vlm": descricao})
fig.text(0.125, 0.07, f"Classe verdadeira: podridão-negra. {len(escolhidas)} de {len(pares)} folhas desta classe, com os erros da CNN primeiro. "
         "Entre parênteses, a confiança indicada por cada modelo.", fontsize=6.8, color=SUAVE, va="top")
gravar(fig, args.destino, "fig4_podridao_negra", aviso(itens), dados=dados)
