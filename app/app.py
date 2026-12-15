"""Aplicação Gradio. Executar com python -m app.app na raiz do projeto."""
import argparse
import html
import logging
import os
import re
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import gradio as gr

from src import chats
from src.apoio import ErroProjeto, RAIZ, agora
from src.config import MODOS, carregar_config
from src.corpus import ler_corpus
from src.imagem import CLASSES, LIMITE_BYTES, FotoInvalida, codificar_imagem, config_cnn, descodificar_imagem, ler_imagem
from src.rag import PERGUNTA_FOTO, responder

PAGINA = Path(__file__).resolve().parent
SEM_VISUAL = '<p class="painel-vazio">Anexar uma fotografia para obter a hipótese visual.</p>'
SEM_FONTES = '<p class="painel-vazio">As referências da última resposta aparecem aqui.</p>'
DGAV = "https://www.dgav.pt/medicamentos/conteudo/produtos-fitofarmaceuticos/divulgacao/"
MESES = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")
# Preferências de apresentação, só no navegador.
JS_INICIO = """() => {
  const raiz = document.documentElement;
  raiz.dataset.tema = localStorage.getItem("vinha-tema") || "claro";
  raiz.dataset.lateral = localStorage.getItem("vinha-lateral") || "aberta";
  raiz.dataset.evidencia = localStorage.getItem("vinha-evidencia") || "aberta";
}"""
JS_TEMA = """() => {
  const raiz = document.documentElement;
  raiz.dataset.tema = raiz.dataset.tema === "escuro" ? "claro" : "escuro";
  localStorage.setItem("vinha-tema", raiz.dataset.tema);
}"""
JS_LATERAL = """() => {
  const raiz = document.documentElement;
  raiz.dataset.lateral = raiz.dataset.lateral === "recolhida" ? "aberta" : "recolhida";
  localStorage.setItem("vinha-lateral", raiz.dataset.lateral);
}"""
JS_EVIDENCIA = """() => {
  const raiz = document.documentElement;
  raiz.dataset.evidencia = raiz.dataset.evidencia === "recolhida" ? "aberta" : "recolhida";
  localStorage.setItem("vinha-evidencia", raiz.dataset.evidencia);
}"""
EXEMPLOS = {
    "Sintomas de míldio": "Como posso reconhecer sintomas de míldio nas folhas da videira?",
    "Doenças do lenho": "Por onde pode entrar na videira o fungo associado à eutipiose?",
}


def modelos_modo(modo, config=None):
    config = config or carregar_config(modo)
    modelos = {"resposta": config.modelo}
    if config.rag:
        modelos["embeddings"] = config.embeddings_modelo
    if config.gerador == "llm":
        cnn = config_cnn()
        modelos["cnn"] = cnn.checkpoint
    return modelos


def html_modelos(modo):
    try:
        modelos = modelos_modo(modo)
        partes = [f"Resposta: <strong>{html.escape(modelos['resposta'])}</strong>"]
        if "embeddings" in modelos:
            partes.append(f"Embeddings RAG: {html.escape(modelos['embeddings'])}")
        if "cnn" in modelos:
            disponivel = (RAIZ / modelos["cnn"]).is_file()
            nota = "" if disponivel else " (ficheiro indisponível)"
            partes.append(f"CNN: {html.escape(modelos['cnn'])}{nota}")
        return '<div class="modelos-modo">' + "".join(f"<span>{parte}</span>" for parte in partes) + "</div>"
    except ErroProjeto as erro:
        return aviso_html(str(erro), erro=True)


def data_curta(iso):
    momento = datetime.fromisoformat(iso).astimezone()
    dias = (date.today() - momento.date()).days
    if dias == 0:
        return f"Hoje, {momento:%H:%M}"
    if dias == 1:
        return "Ontem"
    ano = "" if momento.year == date.today().year else f" {momento.year}"
    return f"{momento.day} {MESES[momento.month - 1]}{ano}"


def escolhas_historico():
    """Título na primeira linha e data na segunda; o CSS distingue as duas."""
    return [(f"{r['titulo']}\n{data_curta(r['guardado'])}", r["id"]) for r in chats.registos()]


def texto_md(texto):
    """Apresenta texto como texto, deixando os links a cargo da aplicação."""
    texto = html.escape(texto, quote=False)
    return re.sub(r"([\\`*_\[\]~|])", r"\\\1", texto)


def url_fonte(fonte):
    link = urlsplit(fonte["url"])
    if link.scheme not in {"https", "http"} or not link.netloc:
        return ""
    return urlunsplit(link._replace(fragment=f"page={fonte['pagina']}"))


def rotulo_fonte(fonte):
    return f"{fonte['doc']}, p. {fonte['pagina']}, {fonte['data']}"


def chat_gradio(chat):
    mensagens = []
    for turno in chat["turnos"]:
        conteudo = texto_md(turno["pergunta"])
        if foto := turno.get("foto") or turno.get("miniatura_chat"):
            conteudo = [conteudo, gr.Image(
                value=descodificar_imagem(foto), render=False, interactive=False,
                show_label=False, container=False, buttons=[], alt_text="Fotografia anexada",
            )]
        elif turno.get("com_foto"):
            conteudo += "\n\n*Fotografia anexada*"
        mensagens.append({"role": "user", "content": conteudo})

        resposta = turno["resposta"]
        fontes = {f"{f['doc']}:{f['pagina']}": f for f in resposta["fontes"]}
        partes = []
        for parte in resposta["partes"]:
            texto = texto_md(parte["texto"])
            for chave in parte["fontes"]:
                fonte = fontes[chave]
                rotulo = rotulo_fonte(fonte)
                link = url_fonte(fonte)
                texto += f" [{rotulo}](<{link}>)" if link else f" [{rotulo}]"
            partes.append(texto)
        mensagem = "\n\n".join(partes) or texto_md(resposta["texto"])
        if resposta["estado"] == "resposta" and not fontes:
            mensagem += "\n\n*Resposta sem consulta ao corpus.*"
        modo = MODOS.get(turno["modo"], turno["modo"])
        modelo = turno.get("modelos", {}).get("resposta", "Modelo não registado")
        mensagem = f"*Modo: {texto_md(modo)} · Modelo: {texto_md(modelo)}*\n\n{mensagem}"
        mensagens.append({"role": "assistant", "content": mensagem})
    return mensagens


def html_visual(visual):
    if visual is None:
        return SEM_VISUAL
    estado = visual["estado"]
    if estado == "rejeitada":
        return f'<p class="erro-visual">{html.escape(visual["descricao"])}</p>'
    classe = CLASSES.get(visual["classe"], "Inconclusiva")
    if estado == "incerta" and visual["classe"]:
        classe += " · hipótese incerta"
    valor = visual["confianca"]
    confianca = ""
    if valor is not None:
        legenda = "Confiança declarada" if visual["motor"] == "VLM" else "Valor softmax da CNN"
        confianca = (
            f'<p class="confianca">{legenda} <strong>{valor:.0%}</strong></p>'
            f'<progress class="barra-visual" aria-label="{legenda}" value="{valor}" max="1"></progress>'
        )
    probabilidades = ""
    if visual["probabilidades"]:
        linhas = []
        for chave, p in sorted(visual["probabilidades"].items(), key=lambda item: -item[1]):
            label = CLASSES.get(chave, "Outra imagem")
            linhas.append(f"<li><span>{html.escape(label)}</span><strong>{p:.0%}</strong></li>")
        probabilidades = f'<ul class="distribuicao">{"".join(linhas)}</ul>'
    return (
        f'<p class="motor">Última fotografia · {visual["motor"]}</p>'
        f'<p class="hipotese">{html.escape(classe)}</p>{confianca}'
        f'<p class="descricao-visual">{html.escape(visual["descricao"])}</p>{probabilidades}'
    )


def html_fontes(resposta):
    if resposta is None:
        return SEM_FONTES
    fontes = resposta["fontes"]
    if not fontes:
        return '<p class="painel-vazio">A última resposta não tem citações.</p>'
    try:
        catalogo = ler_corpus()
    except (OSError, ErroProjeto):
        catalogo = {}
    cartoes = []
    for fonte in fontes:
        rotulo = html.escape(rotulo_fonte(fonte))
        url = url_fonte(fonte)
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">Ver fonte ↗</a>' if url else ""
        antigo = fonte["data"][:4].isdigit() and date.today().year - int(fonte["data"][:4]) >= 5
        origem = catalogo.get(fonte["doc"], {}).get("pais_origem") or ""
        contexto = [f"Fonte: {origem}"] if origem.strip() else []
        if antigo:
            contexto.append("Fonte histórica")
        notas = f'<div class="notas-fonte">{html.escape(" · ".join(contexto))}</div>' if contexto else ""
        # As etiquetas vêm da conversão dos PDF e ficam no índice; só se retiram ao mostrar.
        excerto = re.sub(r"</?mark>", "", fonte["excerto"])
        cartoes.append(
            f'<article class="fonte"><h3>{html.escape(fonte["titulo"])}</h3>'
            '<details><summary><span class="ler-mais">Ler mais</span><span class="ler-menos">Ler menos</span></summary>'
            f'<p class="meta-fonte">{rotulo} · {html.escape(fonte["entidade"])}</p>'
            f'<p class="excerto">“{html.escape(excerto)}”</p>{notas}{link}</details></article>'
        )
    return "".join(cartoes)


def aviso_html(mensagem, erro=False):
    if not mensagem:
        return '<div class="mensagem-estado" role="status"></div>'
    estilo = " estado-erro" if erro else ""
    return f'<div class="mensagem-estado{estilo}" role="status">{html.escape(mensagem)}</div>'


def criar_tema():
    """As cores vêm das variáveis de estilos.css, que definem a paleta clara e a escura."""
    cores = {
        "body_background_fill": "var(--v-fundo)", "body_text_color": "var(--v-texto)",
        "body_text_color_subdued": "var(--v-suave)", "background_fill_primary": "var(--v-cartao)",
        "background_fill_secondary": "var(--v-realce)", "block_background_fill": "var(--v-cartao)",
        "block_border_color": "var(--v-linha)", "border_color_primary": "var(--v-linha)",
        "color_accent_soft": "var(--v-realce)", "border_color_accent": "var(--v-marca)",
        "border_color_accent_subdued": "var(--v-linha)",
        "block_label_background_fill": "transparent", "block_label_border_color": "transparent",
        "block_label_text_color": "var(--v-suave)", "block_title_background_fill": "transparent",
        "block_title_text_color": "var(--v-texto)", "accordion_text_color": "var(--v-texto)",
        "input_background_fill": "var(--v-cartao)", "input_background_fill_focus": "var(--v-cartao)",
        "input_background_fill_hover": "var(--v-cartao)", "input_border_color": "var(--v-linha-forte)",
        "input_border_color_focus": "var(--v-marca)", "input_border_color_hover": "var(--v-linha-forte)",
        "input_placeholder_color": "var(--v-suave)", "button_primary_background_fill": "var(--v-botao)",
        "button_primary_background_fill_hover": "var(--v-botao-hover)", "button_primary_border_color": "transparent",
        "button_primary_border_color_hover": "transparent", "button_primary_text_color": "#ffffff",
        "button_primary_text_color_hover": "#ffffff", "button_secondary_background_fill": "var(--v-cartao)",
        "button_secondary_background_fill_hover": "var(--v-realce)", "button_secondary_border_color": "var(--v-linha)",
        "button_secondary_border_color_hover": "var(--v-linha-forte)", "button_secondary_text_color": "var(--v-marca)",
        "button_secondary_text_color_hover": "var(--v-marca)", "checkbox_label_text_color": "var(--v-texto)",
        "checkbox_background_color": "var(--v-cartao)", "checkbox_background_color_focus": "var(--v-cartao)",
        "checkbox_background_color_hover": "var(--v-cartao)", "checkbox_background_color_selected": "var(--v-botao)",
        "checkbox_border_color": "var(--v-suave)", "checkbox_border_color_focus": "var(--v-marca)",
        "checkbox_border_color_hover": "var(--v-marca)", "checkbox_border_color_selected": "var(--v-botao)",
        "link_text_color": "var(--v-marca)", "link_text_color_hover": "var(--v-marca)",
    }
    tema = gr.themes.Soft(primary_hue="green", neutral_hue="stone", font=["Inter", "system-ui", "sans-serif"])
    return tema.set(**cores, **{f"{chave}_dark": valor for chave, valor in cores.items()})


def criar_app():
    with gr.Blocks(
        title="VitisAI · Assistente de Diagnóstico da Vinha", analytics_enabled=False, delete_cache=(86400, 86400),
    ) as demo:
        estado = gr.State(value=chats.novo_chat)
        exemplos = []
        with gr.Row(elem_id="cabecalho"):
            gr.HTML(
                '<header class="marca"><span class="marca-grafismo" aria-hidden="true"></span>'
                '<h1>VitisAI <span>Assistente de Diagnóstico da Vinha</span></h1></header>',
                elem_id="marca",
            )
            alternar_tema = gr.Button("Alternar modo escuro", elem_id="alternar-tema", min_width=0)
            gr.HTML('<span class="selo">Protótipo experimental</span>', elem_id="selo")
        with gr.Row(elem_id="grelha"):
            with gr.Column(scale=0, min_width=0, elem_id="painel-chats"):
                with gr.Row(elem_id="topo-chats"):
                    gr.HTML('<h2 class="sobretitulo">Conversas</h2>')
                    alternar_lateral = gr.Button(
                        "Mostrar ou recolher conversas", elem_id="alternar-lateral", min_width=0,
                    )
                novo = gr.Button("Nova conversa", variant="primary", elem_id="novo-chat")
                guardadas = gr.Radio(
                    label="Recentes", choices=escolhas_historico(), value=None, interactive=True,
                    container=False, elem_id="lista-chats",
                )
                gr.HTML('<p class="total-chats"></p>', elem_id="rodape-chats")
            with gr.Column(scale=1, min_width=0, elem_id="coluna-chat"):
                with gr.Row(elem_id="topo-conversa"):
                    with gr.Column(scale=1, min_width=0, elem_id="titulo-conversa"):
                        gr.HTML('<p class="sobretitulo">Diagnóstico assistido por IA</p>')
                        nome = gr.Textbox(
                            label="Nome da conversa", show_label=False, container=False,
                            placeholder="Nova conversa", lines=1, min_width=0, elem_id="nome-conversa",
                        )
                    # Ocultos: a gravação é automática e Enter no título muda o nome.
                    renomear = gr.Button("Renomear", visible=False)
                    guardar = gr.Button("Guardar", visible=False)
                conversa = gr.Chatbot(
                    show_label=False, height=350, container=False, elem_id="conversa",
                    buttons=["copy", "copy_all"], feedback_options=[], allow_tags=False,
                    avatar_images=(None, PAGINA / "folha.svg"),
                    placeholder=(
                        '<div class="chat-vazio"><span class="marca-grafismo" aria-hidden="true"></span>'
                        '<strong>O que gostaria de saber sobre a vinha?</strong>'
                        '<p>Introduzir uma pergunta ou enviar uma fotografia para iniciar.</p></div>'
                    ),
                )
                with gr.Row(elem_id="exemplos"):
                    for rotulo, exemplo in EXEMPLOS.items():
                        botao = gr.Button(rotulo, size="sm", variant="secondary")
                        exemplos.append((botao, exemplo))
                estado_ui = gr.HTML(aviso_html(""), elem_id="aviso")
                with gr.Column(elem_id="compositor"):
                    foto = gr.File(
                        label="Fotografia da folha (opcional)", file_types=[".jpg", ".jpeg", ".png"],
                        type="filepath", height=76, elem_id="foto-upload",
                    )
                    repetir_foto = gr.Checkbox(
                        label="Voltar a usar a última fotografia", visible=False, value=False,
                        container=False, elem_id="repetir-foto",
                    )
                    with gr.Row(elem_id="linha-envio"):
                        pergunta = gr.Textbox(
                            label="Pergunta", show_label=False, container=False,
                            placeholder="Introduzir uma pergunta…",
                            lines=2, max_lines=6, min_width=0, scale=1, elem_id="pergunta",
                        )
                        modo = gr.Dropdown(
                            choices=[(label, chave) for chave, label in MODOS.items()],
                            value="llm_cnn_rag", label="Modo de análise", show_label=False, container=False,
                            interactive=True, scale=0, min_width=190, elem_id="modo",
                        )
                        enviar = gr.Button("Enviar", variant="primary", scale=0, min_width=130, elem_id="enviar")
                    modelos_ui = gr.HTML(html_modelos("llm_cnn_rag"), elem_id="modelos-modo")
            with gr.Column(scale=0, min_width=0, elem_id="coluna-lateral"):
                with gr.Row(elem_id="topo-evidencia"):
                    gr.HTML('<p class="sobretitulo">Evidência</p><h2 class="titulo-painel">Detalhes da análise</h2>')
                    alternar_evidencia = gr.Button(
                        "Mostrar ou recolher evidência", elem_id="alternar-evidencia", min_width=0,
                    )
                with gr.Accordion("Identificação visual", open=True, elem_classes="cartao", elem_id="painel-visual"):
                    visual = gr.HTML(SEM_VISUAL)
                    miniatura = gr.Image(
                        show_label=False, type="pil", interactive=False, visible=False, height=175,
                        buttons=["fullscreen"], alt_text="Última fotografia analisada", elem_id="miniatura",
                    )
                    mapa = gr.Image(
                        label="Mapa de atenção da CNN", interactive=False, visible=False, height=175,
                        buttons=["fullscreen"], alt_text="Mapa de atenção da CNN",
                    )
                with gr.Accordion("Fontes citadas", open=True, elem_classes="cartao", elem_id="painel-fontes"):
                    fontes = gr.HTML(SEM_FONTES)
        gr.HTML(
            f'<footer class="vinha-rodape"><span class="icone-aviso" aria-hidden="true"></span>'
            f'<p><strong>Apoio técnico experimental;</strong> confirmar produtos e doses na documentação oficial '
            f'(<a href="{DGAV}" target="_blank" rel="noopener noreferrer">DGAV</a>) ou com um técnico.</p></footer>',
            elem_id="rodape",
        )

        def mostrar(chat, aviso=""):
            turnos = chat["turnos"]
            ultima = turnos[-1]["resposta"] if turnos else None
            turno_visual = next((t for t in reversed(turnos) if t["resposta"].get("visual")), None)
            resultado = turno_visual["resposta"]["visual"] if turno_visual else None
            mini = turno_visual.get("foto") if turno_visual else None
            atencao = resultado.get("mapa_atencao") if resultado else None
            escolhas = escolhas_historico()
            selecionada = chat["id"] if any(identificador == chat["id"] for _, identificador in escolhas) else None
            return {
                estado: chat, conversa: chat_gradio(chat),
                nome: chat.get("titulo", ""),
                guardadas: gr.update(choices=escolhas, value=selecionada),
                visual: html_visual(resultado), fontes: html_fontes(ultima),
                miniatura: gr.update(visible=bool(mini), value=descodificar_imagem(mini) if mini else None),
                mapa: gr.update(visible=bool(atencao), value=descodificar_imagem(atencao) if atencao else None),
                repetir_foto: gr.update(visible=bool(chats.ultima_foto(chat)), value=False),
                pergunta: "", foto: None, estado_ui: aviso_html(aviso),
            }

        def enviar_turno(chat, texto, caminho_foto, modo_escolhido, reutilizar):
            yield {estado_ui: aviso_html("A preparar a resposta no Ollama…")}
            try:
                imagem = ler_imagem(caminho_foto) if caminho_foto else None
                nova_foto = imagem is not None
                imagem_b64 = None
                # Só a reutilização parte da cópia JPEG guardada no histórico.
                if not nova_foto and reutilizar:
                    imagem_b64 = chats.ultima_foto(chat)
                    imagem = descodificar_imagem(imagem_b64) if imagem_b64 else None
                config = carregar_config(modo_escolhido)
                modelos = modelos_modo(modo_escolhido, config)
                resposta = responder(texto, modo_escolhido, chat["turnos"], imagem, config=config, nova_foto=nova_foto)
                dados = resposta.model_dump(exclude={"chamadas", "recuperadas", "consulta"})
                foto_analisada = resposta.visual is not None
                guardar_foto = foto_analisada and resposta.visual.estado != "rejeitada"
                if guardar_foto and nova_foto:
                    imagem_b64 = codificar_imagem(imagem)
                turno = {
                    "pergunta": (texto or "").strip() or PERGUNTA_FOTO, "modo": modo_escolhido,
                    "com_foto": imagem is not None, "nova_foto": nova_foto and foto_analisada,
                    "foto": imagem_b64 if guardar_foto else None,
                    "resposta": dados,
                    "modelos": modelos, "criado": agora(),
                }
                if imagem is not None and not guardar_foto:
                    # A miniatura serve apenas para mostrar o anexo na conversa.
                    turno["miniatura_chat"] = codificar_imagem(imagem, lado_maximo=220)
                chat = {
                    **chat,
                    "modo": modo_escolhido, "turnos": [*chat["turnos"], turno],
                }
                try:
                    chat = chats.guardar(chat)
                    aviso = "Conversa guardada automaticamente."
                except (ErroProjeto, OSError) as erro:
                    aviso = f"Resposta recebida, mas não foi possível guardar a conversa. {erro}"
                if imagem is not None and not foto_analisada:
                    aviso += " A fotografia não foi analisada neste pedido."
                yield mostrar(chat, aviso)
            except FotoInvalida as erro:
                yield {estado_ui: aviso_html(str(erro), erro=True)}
            except ErroProjeto as erro:
                logging.warning("%s", erro, exc_info=erro.__cause__ is not None)
                yield {estado_ui: aviso_html(str(erro), erro=True)}

        def guardar_chat(chat, modo_escolhido):
            try:
                chat = chats.guardar({**chat, "modo": modo_escolhido})
                return {
                    estado: chat, nome: chat["titulo"],
                    estado_ui: aviso_html("Conversa guardada."),
                    guardadas: gr.update(choices=escolhas_historico(), value=chat["id"]),
                }
            except (ErroProjeto, OSError) as erro:
                return {estado_ui: aviso_html(f"Não foi possível guardar. {erro}", erro=True)}

        def selecionar_nome(identificador):
            try:
                return {nome: chats.titulo_chat(chats.abrir(identificador)) if identificador else ""}
            except ErroProjeto as erro:
                return {nome: "", estado_ui: aviso_html(str(erro), erro=True)}

        def aplicar_nome(chat, identificador, titulo):
            try:
                titulo = chats.normalizar_titulo(titulo)
                if not titulo:
                    raise ErroProjeto("Introduzir o novo nome da conversa.")
                # Uma seleção no histórico pode ser diferente da conversa em curso.
                alvo = chats.abrir(identificador) if identificador and identificador != chat["id"] else chat
                alvo = {**alvo, "titulo": titulo}
                if alvo["turnos"]:
                    alvo = chats.guardar(alvo)
                resultado = {nome: titulo, estado_ui: aviso_html("Nome da conversa atualizado.")}
                if alvo["id"] == chat["id"]:
                    resultado[estado] = alvo
                resultado[guardadas] = gr.update(
                    choices=escolhas_historico(), value=alvo["id"] if alvo["turnos"] else None,
                )
                return resultado
            except (ErroProjeto, OSError) as erro:
                return {estado_ui: aviso_html(f"Não foi possível renomear. {erro}", erro=True)}

        def abrir_da_lateral(identificador):
            try:
                chat = chats.abrir(identificador)
                return {
                    **mostrar(chat, "Conversa aberta."), modo: chat["modo"],
                    modelos_ui: html_modelos(chat["modo"]),
                }
            except ErroProjeto as erro:
                return {estado_ui: aviso_html(str(erro), erro=True)}

        saidas = [estado, conversa, visual, fontes, miniatura, mapa, repetir_foto, pergunta, foto, estado_ui, nome, guardadas]
        saidas_gravacao = [estado, nome, guardadas, estado_ui]
        opcoes_evento = {"concurrency_id": "ollama_local", "api_visibility": "private", "show_progress": "hidden"}
        # O histórico Runs do Gradio só regista eventos com API pública.
        gr.on(
            [enviar.click, pergunta.submit], enviar_turno,
            [estado, pergunta, foto, modo, repetir_foto], saidas,
            **{**opcoes_evento, "api_visibility": "public"},
        )
        guardar.click(guardar_chat, [estado, modo], saidas_gravacao, **opcoes_evento)
        # Escolher uma conversa na lista seleciona-a e abre-a.
        guardadas.input(selecionar_nome, guardadas, [nome, estado_ui], **opcoes_evento).then(
            abrir_da_lateral, guardadas, [*saidas, modo, modelos_ui], **opcoes_evento,
        )
        gr.on([renomear.click, nome.submit], aplicar_nome, [estado, guardadas, nome], saidas_gravacao, **opcoes_evento)
        demo.load(lambda: gr.update(choices=escolhas_historico()), outputs=guardadas, **opcoes_evento)
        demo.load(None, js=JS_INICIO)
        alternar_tema.click(None, js=JS_TEMA)
        alternar_lateral.click(None, js=JS_LATERAL)
        alternar_evidencia.click(None, js=JS_EVIDENCIA)
        modo.change(html_modelos, modo, modelos_ui, queue=False, api_visibility="private")
        novo.click(
            lambda: {
                **mostrar(chats.novo_chat()), modo: "llm_cnn_rag", modelos_ui: html_modelos("llm_cnn_rag"),
            },
            outputs=[*saidas, modo, modelos_ui], **opcoes_evento,
        )
        for botao, exemplo in exemplos:
            # O exemplo preenche a caixa. O utilizador decide quando enviar.
            botao.click(lambda valor=exemplo: valor, outputs=pergunta, queue=False, api_visibility="private")
    return demo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta", type=int)
    args = parser.parse_args()
    tema = criar_tema()
    criar_app().queue(default_concurrency_limit=1).launch(
        # No contentor Docker, GRADIO_SERVER_NAME=0.0.0.0 expõe a porta ao anfitrião.
        server_name=os.environ.get("GRADIO_SERVER_NAME", "127.0.0.1"), server_port=args.porta, share=False,
        theme=tema, css_paths=[PAGINA / "inter.css", PAGINA / "estilos.css"], footer_links=["runs"], run_history=True,
        max_file_size=LIMITE_BYTES, enable_monitoring=False,
        # A pasta data inclui o modelo atual. O caminho antigo protege instalações anteriores.
        blocked_paths=[str(RAIZ / pasta) for pasta in ("data", "runs", "configs", "modelo_keras_cnn", "estudo")],
    )


if __name__ == "__main__":
    main()
