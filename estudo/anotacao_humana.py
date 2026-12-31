"""Anotação humana de uma amostra de respostas com RAG: sortear, criar a página e juntar as folhas."""
import argparse
import csv
import io
import json
import random
import unicodedata
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from src.apoio import ErroProjeto, escrever_atomico

from . import PASTA_ANOTACOES
from .metricas import (COLUNAS_ANOTACAO, VALIDAS, agrupar, assinatura_json, carregar, csv_gravar, csv_ler, kappa,
                       partes_anotaveis)
from .pacote_ia import PASTA_ANOTACOES_IA

MODELO_PAGINA = Path(__file__).with_name("anotacao_humana_modelo.html")
# Condição e temperatura de cada grupo do sorteio, pela ordem em que são sorteados.
GRUPOS = (("llm_cnn_rag", 0), ("llm_rag_sem_limiar", 0), ("llm_cnn_rag", 0.7), ("llm_rag_sem_limiar", 0.7))
TIPOS_ERRO = {"inventado", "fonte_errada", "desatualizado", "sem_citacao", "outro"}
COLUNAS_AMOSTRA = ("codigo", "chave_resposta", "id_pergunta", "condicao", "temperatura", "n_afirmacoes",
                   "n_respostas_iguais", "anotador_1", "anotador_2")
COLUNAS_CONCORDANCIA = ("comparacao", "campo", "n", "acordo", "kappa_cohen")
LIMITE_AFIRMACAO = 350  # A geração corta aos 360 caracteres; o texto guardado pode ficar um pouco mais curto.


def conteudo(item):
    """Respostas com o mesmo conteúdo só precisam de ser anotadas uma vez."""
    return item["referencia"]["id"], tuple(
        (parte["texto"], tuple(parte["fontes"]), tuple(parte["trechos"]))
        for _, parte in partes_anotaveis(item, "texto"))


def grupo(item):
    return item["modo"], float(item["temperatura"])


def sortear(itens, total, semente):
    """Reparte o total pelos grupos. Em cada um, escolhe primeiro as perguntas com menos respostas cobertas."""
    sorteio = random.Random(semente)
    respostas = sorted((i for i in itens if i["estado"] == "resposta"), key=lambda i: i["chave"])
    quotas = [total // len(GRUPOS)] * len(GRUPOS)
    for posicao in (0, 2, 1, 3)[:total % len(GRUPOS)]:  # O que sobra vai para o RAG com corte.
        quotas[posicao] += 1
    escolhidas, vistos = [], set()
    for (modo, temperatura), quota in zip(GRUPOS, quotas):
        por_pergunta = agrupar([i for i in respostas if grupo(i) == (modo, temperatura)],
                               lambda i: i["referencia"]["id"])
        for _ in range(quota):
            cobertura = {p: sum(conteudo(i) in vistos for i in r) / len(r) for p, r in por_pergunta.items()}
            menor = min(cobertura.values(), default=1)
            if menor == 1:
                raise ErroProjeto(f"Não há respostas diferentes suficientes em {modo} a temperatura {temperatura}.")
            pergunta = sorteio.choice(sorted(p for p, valor in cobertura.items() if valor == menor))
            item = sorteio.choice([i for i in por_pergunta[pergunta] if conteudo(i) not in vistos])
            vistos.add(conteudo(item))
            escolhidas.append(item)
    return escolhidas


def distribuir(escolhidas, itens, anotadores, semente):
    """Dá o mesmo número de respostas a cada par, com as da mesma pergunta seguidas para poupar leitura."""
    pares = [list(par) for par in combinations(anotadores, 2)]
    if len(set(anotadores)) != len(anotadores) or not pares:
        raise ErroProjeto("São precisos pelo menos dois anotadores, com nomes diferentes.")
    if len(escolhidas) % len(pares):
        raise ErroProjeto(f"O número de respostas tem de ser múltiplo de {len(pares)}, o número de pares.")
    sorteio = random.Random(semente)
    sorteio.shuffle(pares)
    por_par = len(escolhidas) // len(pares)
    iguais = agrupar([i for i in itens if i["estado"] == "resposta"], conteudo)
    linhas = []
    for posicao, item in enumerate(sorted(escolhidas, key=lambda i: (i["referencia"]["id"], i["chave"]))):
        par = pares[posicao // por_par]
        primeiro, segundo = par if posicao % 2 else par[::-1]
        linhas.append({
            "codigo": f"R{posicao + 1:02d}", "chave_resposta": item["chave"], "id_pergunta": item["referencia"]["id"],
            "condicao": item["modo"], "temperatura": item["temperatura"],
            "n_afirmacoes": len(list(partes_anotaveis(item, "texto"))),
            "n_respostas_iguais": len(iguais[conteudo(item)]) - 1, "anotador_1": primeiro, "anotador_2": segundo,
        })
    return linhas


def versao(amostra):
    """Identifica a amostra, para nenhuma folha ser lida com a distribuição errada."""
    return assinatura_json([{c: str(linha[c]) for c in COLUNAS_AMOSTRA} for linha in amostra])[:12]


def nome_ficheiro(pessoa):
    simples = unicodedata.normalize("NFKD", pessoa).encode("ascii", "ignore").decode().lower()
    return "_".join(simples.split()) + ".csv"


def dados_resposta(item):
    recuperadas = {p["id"]: p for p in item.get("recuperadas") or []}
    afirmacoes, fixos = [], {}
    for numero, parte in partes_anotaveis(item, "texto"):
        if any(t not in recuperadas for t in parte["trechos"]):
            raise ErroProjeto(f"{item['chave']}: há um trecho citado que não está na resposta guardada.")
        trechos = [recuperadas[t] for t in parte["trechos"]]
        afirmacoes.append({
            "numero": str(numero), "texto": parte["texto"],
            "cortada": len(parte["texto"]) >= LIMITE_AFIRMACAO and parte["texto"][-1] not in ".!?",
            "trechos": [{"titulo": t.get("titulo") or t["doc"], "doc": t["doc"], "pagina": t["pagina"],
                         "url": t.get("url", ""), "texto": t["texto"]} for t in trechos],
        })
        if not parte["fontes"]:  # O protocolo fixa esta marca.
            fixos[str(numero)] = {"suportada": "N", "tipo_erro": "sem_citacao"}
    referencia = item["referencia"]
    return {"pergunta": referencia["pergunta"], "referencia": referencia["resposta_ref"],
            "sem_resposta": referencia["expected_action"] == "recusar", "afirmacoes": afirmacoes,
            "fixos": {"afirmacoes": fixos}}


def criar_pagina(caminho, dados):
    texto = json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c")
    pagina = MODELO_PAGINA.read_text(encoding="utf-8").replace("__DADOS__", texto)
    escrever_atomico(caminho, lambda f: f.write(pagina.encode("utf-8")))


def preparar(nome, anotadores, total, semente, receber="", destino=PASTA_ANOTACOES):
    manifesto, itens = carregar(nome)
    if manifesto["parametros"]["tipo"] != "texto":
        raise ErroProjeto("A amostra só abrange execuções de texto.")
    caminho = destino / nome / "amostra.csv"
    if caminho.exists():
        # Um novo sorteio invalidava as folhas já distribuídas.
        print(f"A amostra já existe e mantém-se: {caminho}")
    else:
        csv_gravar(caminho, COLUNAS_AMOSTRA, distribuir(sortear(itens, total, semente), itens, anotadores, semente))
    amostra = csv_ler(caminho)
    por_chave = {i["chave"]: i for i in itens}
    pessoas = sorted({linha[c] for linha in amostra for c in ("anotador_1", "anotador_2")})
    pagina = destino / nome / "local/anotar.html"
    criar_pagina(pagina, {
        "modo": "anotar", "versao": versao(amostra), "receber": receber,
        "pessoas": [{"nome": p, "ficheiro": nome_ficheiro(p),
                     "codigos": [r["codigo"] for r in amostra if p in (r["anotador_1"], r["anotador_2"])]}
                    for p in pessoas],
        "respostas": {r["codigo"]: dados_resposta(por_chave[r["chave_resposta"]]) for r in amostra},
    })
    for p in pessoas:
        minhas = [r for r in amostra if p in (r["anotador_1"], r["anotador_2"])]
        print(f"  {p}: {len(minhas)} respostas, {sum(int(r['n_afirmacoes']) for r in minhas)} afirmações")
    print(f"Página para enviar ao grupo: {pagina}")


def ler_folha(caminho):
    """Aceita também uma folha regravada pelo Excel, que troca o separador e a codificação."""
    dados = caminho.read_bytes()
    try:
        texto = dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = dados.decode("cp1252")
    cabecalho = texto.partition("\n")[0]
    return list(csv.DictReader(io.StringIO(texto), delimiter=";" if ";" in cabecalho else ","))


def ler_marcas(caminho, amostra, codigos=None):
    """Confere uma folha e devolve o nome e as marcas {(código, campo): (valor, tipo de erro)}."""
    linhas = ler_folha(caminho)
    if not linhas or not {"versao", "anotador", "codigo", "afirmacao", "suportada", "tipo_erro",
                          "resposta_correta", "nota"} <= set(linhas[0]):
        raise ErroProjeto(f"{caminho.name}: não é uma folha exportada pela página.")
    if {linha["versao"] for linha in linhas} != {versao(amostra)}:
        raise ErroProjeto(f"{caminho.name}: foi criada com outra versão da página.")
    nomes = {linha["anotador"] for linha in linhas}
    if len(nomes) != 1:
        raise ErroProjeto(f"{caminho.name}: tem mais de um nome.")
    pessoa = nomes.pop()
    marcas = {}
    for linha in linhas:
        codigo, numero = linha["codigo"], linha["afirmacao"]
        marca, erro = linha["suportada"], linha["tipo_erro"]
        if marca not in VALIDAS or (erro not in TIPOS_ERRO if marca != "S" else erro):
            raise ErroProjeto(f"{caminho.name}: marca em falta ou inválida em {codigo}, afirmação {numero}.")
        marcas[codigo, numero] = marca, erro
        if numero == "1":
            if linha["resposta_correta"] not in {"S", "N"}:
                raise ErroProjeto(f"{caminho.name}: falta dizer se a resposta {codigo} está correta.")
            marcas[codigo, "correta"] = linha["resposta_correta"], ""
    if codigos is None:
        codigos = {r["codigo"] for r in amostra if pessoa in (r["anotador_1"], r["anotador_2"])}
    esperadas = {(r["codigo"], str(n)) for r in amostra if r["codigo"] in codigos
                 for n in range(1, int(r["n_afirmacoes"]) + 1)} | {(c, "correta") for c in codigos}
    if set(marcas) != esperadas or not codigos:
        raise ErroProjeto(f"{caminho.name}: as respostas não são as distribuídas a {pessoa}.")
    return pessoa, marcas, {linha["codigo"]: linha["nota"] for linha in linhas if linha["nota"]}


def linhas_folha(nome, item, marcas, codigo, quem):
    """Linhas de uma resposta no formato lido por estudo.metricas."""
    ref = item["referencia"]
    for numero, parte in partes_anotaveis(item, "texto"):
        marca, erro = marcas.get((codigo, str(numero)), ("", ""))
        yield {
            "id_afirmacao": f"{item['chave']}:{numero}", "chave_resposta": item["chave"], "id_pergunta": ref["id"],
            "condicao": item["modo"], "temperatura": item["temperatura"], "repeticao": item["repeticao"],
            "pergunta": ref["pergunta"], "afirmacao": parte["texto"], "fonte_citada": " | ".join(parte["fontes"]),
            "trechos_no_json": " | ".join(parte["trechos"]), "resposta_ref": ref["resposta_ref"], "suportada": marca,
            "resposta_correta": marcas.get((codigo, "correta"), ("", ""))[0] if numero == 1 else "",
            "tipo_erro": erro, "anotador": quem, "origem_sha256": assinatura_json([nome, item, numero]),
        }


def concordancia(comparacao, primeiras, segundas):
    """Compara marcas de respostas diferentes; as cópias de uma resposta não contam."""
    comuns = sorted(primeiras.keys() & segundas.keys())
    for campo in ("suportada", "resposta_correta"):
        a, b = [[marcas[c][0] for c in comuns if (c[1] == "correta") == (campo == "resposta_correta")]
                for marcas in (primeiras, segundas)]
        if a:
            valor = kappa(a, b)
            yield {"comparacao": comparacao, "campo": campo, "n": len(a),
                   "acordo": sum(x == y for x, y in zip(a, b)) / len(a), "kappa_cohen": "" if valor is None else valor}


def juntar(nome, aceitar_faltas=False, destino=PASTA_ANOTACOES, pasta_ia=PASTA_ANOTACOES_IA):
    _, itens = carregar(nome)
    pasta = destino / nome
    local = pasta / "local"
    amostra = csv_ler(pasta / "amostra.csv")
    if not amostra:
        raise ErroProjeto("Falta a amostra. Executar primeiro o passo preparar.")
    folhas, notas = {}, defaultdict(list)
    for caminho in sorted((local / "folhas").glob("*.csv")):
        pessoa, marcas, comentarios = ler_marcas(caminho, amostra)
        if pessoa in folhas:
            raise ErroProjeto(f"Há mais de uma folha de {pessoa}. Deixar só a mais recente.")
        folhas[pessoa] = marcas
        for codigo, texto in comentarios.items():
            notas[codigo].append(f"{pessoa}: {texto}")
    faltam = sorted({r[c] for r in amostra for c in ("anotador_1", "anotador_2")} - folhas.keys())
    print(f"Folhas recebidas: {', '.join(sorted(folhas)) or 'nenhuma'}")
    if faltam and not (aceitar_faltas and folhas):
        raise ErroProjeto(f"Faltam as folhas de: {', '.join(faltam)}. Colocá-las em {local / 'folhas'}.")

    # Primeira e segunda opinião de cada resposta, dadas por pessoas que variam com o par.
    opinioes = [{chave: valor for r in amostra for chave, valor in folhas.get(r[coluna], {}).items()
                 if chave[0] == r["codigo"]} for coluna in ("anotador_1", "anotador_2")]
    acordadas, desacordos = {}, defaultdict(list)
    for chave in opinioes[0].keys() | opinioes[1].keys():
        dadas = [o[chave] for o in opinioes if chave in o]
        if len(set(dadas)) == 1:
            acordadas[chave] = dadas[0]
        else:
            desacordos[chave[0]].append(chave[1])

    por_chave = {i["chave"]: i for i in itens}
    decisoes = local / "decisoes.csv"
    if desacordos and decisoes.is_file():
        _, decididas, _ = ler_marcas(decisoes, amostra, set(desacordos))
        if any(decididas[c] != valor for c, valor in acordadas.items() if c in decididas):
            raise ErroProjeto("decisoes.csv altera marcas em que os dois anotadores já concordavam.")
        acordadas.update(decididas)
        pendentes = {}
    else:
        pendentes = desacordos

    for coluna, opiniao in zip(("anotador_1", "anotador_2"), opinioes):
        csv_gravar(pasta / f"{coluna}.csv", COLUNAS_ANOTACAO, [
            linha for r in amostra if (r["codigo"], "correta") in opiniao
            for linha in linhas_folha(nome, por_chave[r["chave_resposta"]], opiniao, r["codigo"], r[coluna])])

    tabela = list(concordancia("anotador 1 e anotador 2", *opinioes))
    por_conteudo = {conteudo(por_chave[r["chave_resposta"]]): r for r in amostra
                    if (r["codigo"], "correta") in acordadas or r["codigo"] in pendentes}
    if pendentes:
        (pasta / "consenso.csv").unlink(missing_ok=True)  # Um consenso anterior deixou de corresponder às folhas.
        respostas = {}
        for r in amostra:
            codigo = r["codigo"]
            if codigo not in pendentes:
                continue
            dados = dados_resposta(por_chave[r["chave_resposta"]])
            dados["fixos"] = {"afirmacoes": {n: dict(zip(("suportada", "tipo_erro"), acordadas[c, n]))
                                            for c, n in acordadas if c == codigo and n != "correta"}}
            if (codigo, "correta") in acordadas:
                dados["fixos"]["correta"] = acordadas[codigo, "correta"][0]
            dados["opinioes"] = {campo: [{"nome": r[coluna], "marca": o[codigo, campo][0], "erro": o[codigo, campo][1]}
                                         for coluna, o in zip(("anotador_1", "anotador_2"), opinioes)]
                                 for campo in pendentes[codigo]}
            dados["notas"] = notas[codigo]
            respostas[codigo] = dados
        criar_pagina(local / "desacordos.html", {
            "modo": "desacordos", "versao": versao(amostra), "receber": "", "respostas": respostas,
            "pessoas": [{"nome": "Grupo", "ficheiro": "decisoes.csv", "codigos": list(respostas)}]})
        print(f"Há {sum(map(len, pendentes.values()))} desacordos em {len(pendentes)} respostas.")
        print(f"Resolver em {local / 'desacordos.html'}, guardar decisoes.csv em {local} e repetir este comando.")
    else:
        consenso = []
        for item in sorted(itens, key=lambda i: i["chave"]):
            if item["estado"] != "resposta":
                continue
            linha = por_conteudo.get(conteudo(item))
            if linha:  # A decisão vale para todas as respostas com o mesmo conteúdo.
                quem = [linha[c] for c in ("anotador_1", "anotador_2") if linha[c] in folhas]
                consenso.extend(linhas_folha(nome, item, acordadas, linha["codigo"], "; ".join(quem)))
            elif not item.get("rag"):  # Sem RAG não há fontes; a correção fica por anotar.
                marcas = {("", str(n)): ("N", "sem_citacao") for n, _ in partes_anotaveis(item, "texto")}
                consenso.extend(linhas_folha(nome, item, marcas, "", "regra do protocolo: sem fonte citada"))
        csv_gravar(pasta / "consenso.csv", COLUNAS_ANOTACAO, consenso)
        da_ia = {r["id_afirmacao"]: r for r in csv_ler(pasta_ia / nome / "consenso.csv")}
        marcas_ia = {}
        for r in amostra:
            for numero in range(1, int(r["n_afirmacoes"]) + 1):
                linha = da_ia.get(f"{r['chave_resposta']}:{numero}")
                if linha and linha["suportada"] in VALIDAS:
                    marcas_ia[r["codigo"], str(numero)] = linha["suportada"], ""
                    if numero == 1 and linha["resposta_correta"]:
                        marcas_ia[r["codigo"], "correta"] = linha["resposta_correta"], ""
        tabela.extend(concordancia("consenso humano e IA", acordadas, marcas_ia))
        print(f"Consenso completo: {pasta / 'consenso.csv'}")
    csv_gravar(pasta / "concordancia.csv", COLUNAS_CONCORDANCIA, tabela)
    for r in tabela:
        valor = f"{r['kappa_cohen']:.2f}" if r["kappa_cohen"] != "" else "não definido"
        print(f"  {r['comparacao']}, {r['campo']}: acordo {r['acordo']:.0%}, kappa {valor} (n = {r['n']})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="acao", required=True)
    inicio = sub.add_parser("preparar", help="Sortear as respostas, distribuí-las e criar a página de anotação.")
    inicio.add_argument("--anotadores", nargs="+", required=True, help="Nomes, entre aspas.")
    inicio.add_argument("--respostas", type=int, default=50)
    inicio.add_argument("--semente", type=int, default=2026)
    inicio.add_argument("--receber", default="", help="Nome de quem recebe as folhas, mostrado na página.")
    fim = sub.add_parser("juntar", help="Juntar as folhas recebidas, medir a concordância e criar o consenso.")
    fim.add_argument("--aceitar-faltas", action="store_true", help="Fechar sem as folhas que não foram entregues.")
    for comando in (inicio, fim):
        comando.add_argument("--execucao", required=True)
    args = parser.parse_args()
    try:
        if args.acao == "preparar":
            preparar(args.execucao, args.anotadores, args.respostas, args.semente, args.receber)
        else:
            juntar(args.execucao, args.aceitar_faltas)
    except (ErroProjeto, OSError, ValueError) as erro:
        parser.exit(1, f"{erro}\n")


if __name__ == "__main__":
    main()
