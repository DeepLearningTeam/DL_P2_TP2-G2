"""Código partilhado pelas figuras do relatório."""
import argparse
import sys
from pathlib import Path

try:
    import matplotlib
except ImportError:
    sys.exit("Falta o matplotlib: .\\.venv\\Scripts\\python.exe -m pip install matplotlib==3.11.2")
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from estudo import metricas
from src.apoio import ErroProjeto

SAIDA = Path(__file__).resolve().parent / "saida"
EXECUCAO_TEXTO = "texto-final"
EXECUCOES_IMAGEM = ("visao-final-teste", "visao-final-holdout")
SPLITS = {"validacao": "validação", "teste": "teste", "holdout": "holdout"}

TINTA, SUAVE, GRELHA = "#191919", "#666666", "#e4e4e4"
AZUL, LARANJA, VERDE = "#257de0", "#f47230", "#00b894"
# A cor segue sempre a mesma condição ou o mesmo modelo, em todas as figuras.
CONDICOES = {"llm_cnn": ("Sem RAG", VERDE), "llm_rag_sem_limiar": ("RAG sem corte", LARANJA),
             "llm_cnn_rag": ("RAG com corte", AZUL)}
MODELOS = {"cnn": ("CNN (ResNet50)", AZUL), "vlm": ("VLM zero-shot", LARANJA)}
CLASSES = {"black_rot": "podridão-negra", "esca": "esca", "leaf_blight": "mancha-das-folhas", "saudavel": "saudável",
           "outro": "outro"}
DOENCAS = {"black_rot": "Podridão-negra", "mildio": "Míldio", "oidio": "Oídio", "podridao_cinzenta": "Podridão-cinzenta",
           "mancha_das_folhas": "Mancha-das-folhas", "flavescencia_dourada": "Flavescência dourada",
           "doenca_de_pierce": "Doença de Pierce", "doencas_do_lenho": "Doenças do lenho", "nematodes_galhas": "Nemátodes das galhas",
           "protecao_integrada": "Proteção integrada"}
TIPOS = {"epidemiologia": "Epidemiologia", "estimativa_risco": "Estimativa de risco", "fenologia": "Fenologia",
         "medida_preventiva": "Medida preventiva", "medida_sanitaria": "Medida sanitária", "metodologia": "Metodologia",
         "sintomas": "Sintomas", "tratamento": "Tratamento", "biologia": "Biologia", "agente_causal": "Agente causal",
         "impacto": "Impacto", "regulamentacao": "Regulamentação"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": TINTA, "axes.labelcolor": SUAVE,
    "xtick.color": SUAVE, "ytick.color": TINTA, "axes.edgecolor": GRELHA, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRELHA, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "pdf.fonttype": 42, "svg.fonttype": "none",
})


def argumentos(descricao):
    p = argparse.ArgumentParser(description=descricao)
    p.add_argument("--destino", type=Path, default=SAIDA, help="Pasta das figuras.")
    p.add_argument("--anotacoes", type=Path, default=metricas.PASTA_ANOTACOES, help="Pasta das folhas de anotação.")
    return p


def carregar(nome):
    """Manifesto e itens de uma execução guardada, com mensagem curta se ainda não existir."""
    try:
        return metricas.carregar(nome)
    except ErroProjeto as erro:
        sys.exit(str(erro))


def consenso(nome, itens, pasta):
    """Linhas do consenso conferidas contra as respostas guardadas; lista vazia se nada estiver anotado."""
    caminho = pasta / nome / "consenso.csv"
    linhas = metricas.filtrar_anotacoes(metricas.csv_ler(caminho), itens, "texto", nome)
    anotadas = sum(r["suportada"] in metricas.VALIDAS for r in linhas)
    if not anotadas:
        print(f"Sem anotações preenchidas em {caminho}.")
        return []
    if anotadas < len(linhas):
        print(f"Anotação incompleta: {anotadas} de {len(linhas)} afirmações.")
    return linhas


def aviso(itens, linhas=()):
    """Texto que impede confundir um ensaio com resultados finais."""
    partes = []
    splits = {i["split"] for i in itens}
    if not splits <= {"teste", "holdout"}:
        partes.append("dados de validação")
    if any(r.get("anotador") == "FICTICIO" for r in linhas):
        partes.append("anotações fictícias")
    return "ENSAIO: " + " e ".join(partes) + ". Não usar no relatório." if partes else ""


def gravar(fig, destino, nome, texto_aviso="", formatos=("png", "pdf"), dados=None):
    if texto_aviso and destino.resolve().is_relative_to(SAIDA):
        sys.exit("A pasta saida/ só recebe figuras finais. Para um ensaio, indicar outra pasta com --destino.")
    destino.mkdir(parents=True, exist_ok=True)
    if texto_aviso:
        # Acima de tudo o que já está desenhado, para não tapar a legenda.
        fig.canvas.draw()
        topo = fig.get_tightbbox().y1 / fig.get_figheight()
        fig.text(0.5, topo + 0.12 / fig.get_figheight(), texto_aviso, ha="center", va="bottom", color="#b3261e", fontsize=9, fontweight="bold")
    for formato in formatos:
        fig.savefig(destino / f"{nome}.{formato}", dpi=300, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    plt.close(fig)
    if dados:
        metricas.csv_gravar(destino / f"{nome}.csv", list(dados[0]), dados)
    print(f"{nome}: {destino}")
