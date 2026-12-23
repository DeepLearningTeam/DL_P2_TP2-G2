"""Anotação humana: sorteio, distribuição, leitura das folhas e consenso. Só dados fictícios."""
import contextlib
import csv
import io
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from estudo import anotacao_humana as humana
from estudo import metricas
from src.apoio import ErroProjeto

PESSOAS = ["Ana Sá", "Bruno", "Carla"]


def resposta(chave, modo, temperatura, pergunta, texto, repeticao=1, rag=True):
    return {
        "chave": chave, "estado": "resposta", "modo": modo, "temperatura": temperatura, "repeticao": repeticao,
        "rag": rag, "tipo": "texto", "modelo": "ensaio", "split": "validacao", "seed": 1, "latencia_s": 1, "top_k": 5,
        "data": "2026-12-22", "fontes": [],
        "referencia": {"id": pergunta, "pergunta": f"Pergunta {pergunta}?", "resposta_ref": "Referência.",
                       "expected_action": "responder", "doc_id": "D02", "pagina_pdf": "6"},
        "recuperadas": [{"id": "t1", "doc": "D02", "pagina": 6, "texto": "Excerto </script> fictício."}] if rag else [],
        "partes": [{"texto": texto, "fontes": ["D02:6"] if rag else [], "trechos": ["t1"] if rag else []}],
    }


class AnotacaoHumana(unittest.TestCase):
    def setUp(self):
        self.itens = []
        for g, (modo, temperatura) in enumerate(humana.GRUPOS):
            for p in range(4):
                for n in (1, 2):  # A segunda repetição é igual à primeira.
                    self.itens.append(resposta(f"g{g}p{p}n{n}", modo, temperatura, f"Q{p}", f"Texto {g}{p}.", n))
        self.itens.append(resposta("sem_rag", "llm_cnn", 0, "Q0", "Texto sem fonte.", rag=False))
        manifesto = {"execucao": "ensaio", "parametros": {
            "tipo": "texto", "temperaturas": [0, 0.7], "split": "validacao", "commit": "abc"}}
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.raiz = Path(temporaria.name)
        self.pasta = self.raiz / "ensaio"
        for modulo in (humana, metricas):
            troca = patch.object(modulo, "carregar", return_value=(manifesto, self.itens))
            troca.start()
            self.addCleanup(troca.stop)
        self.correr(humana.preparar, "ensaio", PESSOAS, 12, 1, "Ana Sá", self.raiz)
        self.amostra = metricas.csv_ler(self.pasta / "amostra.csv")

    def correr(self, funcao, *args):
        with contextlib.redirect_stdout(io.StringIO()) as saida:
            funcao(*args)
        return saida.getvalue()

    def juntar(self, faltas=False):
        return self.correr(humana.juntar, "ensaio", faltas, self.raiz, self.raiz / "ia")

    def folha(self, pessoa, trocas=None, codigos=None, ficheiro=None, **formato):
        """Escreve a folha que a página exportaria. Por omissão, tudo apoiado e correto."""
        caminho = self.pasta / "local" / (ficheiro or f"folhas/{humana.nome_ficheiro(pessoa)}")
        caminho.parent.mkdir(parents=True, exist_ok=True)
        with caminho.open("w", encoding=formato.get("encoding", "utf-8-sig"), newline="") as f:
            escritor = csv.writer(f, delimiter=formato.get("delimiter", ","))
            escritor.writerow(["versao", "anotador", "codigo", "afirmacao", "suportada", "tipo_erro",
                               "resposta_correta", "nota"])
            for r in self.amostra:
                if r["codigo"] in codigos if codigos else pessoa in (r["anotador_1"], r["anotador_2"]):
                    marca, erro, correta = (trocas or {}).get(r["codigo"], ("S", "", "S"))
                    escritor.writerow([humana.versao(self.amostra), pessoa, r["codigo"], 1, marca, erro, correta,
                                       "Dúvida; com\nduas linhas"])

    def test_amostra_reparte_grupos_e_pares_sem_textos_repetidos(self):
        self.assertEqual(set(Counter((r["condicao"], r["temperatura"]) for r in self.amostra).values()), {3})
        self.assertEqual(set(Counter(frozenset((r["anotador_1"], r["anotador_2"])) for r in self.amostra).values()), {4})
        por_chave = {i["chave"]: i for i in self.itens}
        self.assertEqual(len({humana.conteudo(por_chave[r["chave_resposta"]]) for r in self.amostra}), 12)

    def test_repetir_preparar_mantem_a_amostra(self):
        antes = (self.pasta / "amostra.csv").read_bytes()
        self.correr(humana.preparar, "ensaio", PESSOAS, 12, 99, "", self.raiz)
        self.assertEqual((self.pasta / "amostra.csv").read_bytes(), antes)

    def test_pagina_nao_mostra_a_condicao_nem_fecha_o_bloco_de_dados(self):
        pagina = (self.pasta / "local/anotar.html").read_text(encoding="utf-8")
        for termo in ("llm_cnn_rag", "llm_rag_sem_limiar", "g0p", "Excerto </script>"):
            self.assertNotIn(termo, pagina)
        self.assertIn("Excerto \\u003c/script> fictício.", pagina)

    def test_afirmacao_cortada_pelo_limite_e_assinalada(self):
        for texto, cortada in (("a" * 359, True), ("a" * 359 + ".", False), ("Curta", False)):
            dados = humana.dados_resposta(resposta("x", "llm_cnn_rag", 0, "Q1", texto))
            self.assertEqual(dados["afirmacoes"][0]["cortada"], cortada)

    def test_folha_em_falta_repetida_ou_incompleta_impede_a_juncao(self):
        self.folha(PESSOAS[0])
        self.folha(PESSOAS[1])
        with self.assertRaisesRegex(ErroProjeto, "Faltam as folhas de: Carla"):
            self.juntar()
        self.folha(PESSOAS[2], {r["codigo"]: ("N", "", "N") for r in self.amostra})
        with self.assertRaisesRegex(ErroProjeto, "marca em falta ou inválida"):
            self.juntar()
        self.folha(PESSOAS[2])
        self.folha(PESSOAS[2], ficheiro="folhas/carla (1).csv")
        with self.assertRaisesRegex(ErroProjeto, "mais de uma folha de Carla"):
            self.juntar()

    def test_folha_de_outra_amostra_e_recusada(self):
        self.folha(PESSOAS[0])
        self.amostra[0]["anotador_1"] = "Outra pessoa"
        with self.assertRaisesRegex(ErroProjeto, "outra versão"):
            humana.ler_marcas(self.pasta / "local/folhas/ana_sa.csv", self.amostra)

    def test_desacordo_so_fecha_com_a_decisao_do_grupo(self):
        alvo = self.amostra[0]
        for pessoa in PESSOAS:
            trocas = {alvo["codigo"]: ("N", "inventado", "S")} if pessoa == alvo["anotador_2"] else {}
            self.folha(pessoa, trocas, delimiter=";", encoding="cp1252")  # Como o Excel regrava.
        self.assertIn("Há 1 desacordos em 1 respostas", self.juntar())
        self.assertTrue((self.pasta / "local/desacordos.html").is_file())
        self.assertFalse((self.pasta / "consenso.csv").exists())

        self.folha("Grupo", {alvo["codigo"]: ("parcial", "outro", "N")}, {alvo["codigo"]}, "decisoes.csv")
        with self.assertRaisesRegex(ErroProjeto, "já concordavam"):  # A correção não estava em desacordo.
            self.juntar()
        self.folha("Grupo", {alvo["codigo"]: ("parcial", "outro", "S")}, {alvo["codigo"]}, "decisoes.csv")
        self.juntar()
        consenso = {r["chave_resposta"]: r for r in metricas.csv_ler(self.pasta / "consenso.csv")}
        base = alvo["chave_resposta"][:-1]
        for n in "12":  # A decisão vale também para a repetição igual.
            self.assertEqual((consenso[base + n]["suportada"], consenso[base + n]["tipo_erro"]), ("parcial", "outro"))
        self.assertEqual((consenso["sem_rag"]["suportada"], consenso["sem_rag"]["resposta_correta"]), ("N", ""))
        self.assertEqual(len(consenso), 25)
        acordo = {r["campo"]: float(r["acordo"]) for r in metricas.csv_ler(self.pasta / "concordancia.csv")}
        self.assertAlmostEqual(acordo["suportada"], 11 / 12)  # Medido antes da decisão conjunta.
        self.assertEqual(acordo["resposta_correta"], 1)

    def test_resumo_aceita_as_folhas_e_publica_a_cobertura(self):
        for pessoa in PESSOAS:
            self.folha(pessoa)
        self.juntar()
        with contextlib.redirect_stdout(io.StringIO()):
            metricas.resumir(["ensaio"], self.raiz / "saida", 10, self.raiz)
        valores = {(r["condicao"], r["metrica"]): float(r["valor"]) for r in
                   metricas.csv_ler(self.raiz / "saida/tabelas/tabela2.csv")
                   if r["temperatura"] in ("0", "0.0") and r["valor"]}
        self.assertEqual(valores["llm_cnn_rag", "fidelidade"], 1)
        self.assertEqual(valores["llm_cnn_rag", "cobertura_fidelidade"], 0.75)
        self.assertEqual(valores["llm_cnn", "fidelidade"], 0)

    def test_entrega_em_falta_conta_uma_opiniao_sem_entrar_na_concordancia(self):
        self.folha(PESSOAS[0])
        self.folha(PESSOAS[1])
        self.juntar(faltas=True)
        self.assertEqual(len(metricas.csv_ler(self.pasta / "consenso.csv")), 25)
        tabela = metricas.csv_ler(self.pasta / "concordancia.csv")
        self.assertEqual({r["n"] for r in tabela}, {"4"})


if __name__ == "__main__":
    unittest.main()
