import base64
import unicodedata
from pathlib import Path
from html import escape
from components.metadados import METADADOS
from api.api_client import consultar_catalogo, MODO_MOCK, ErroAPI

import streamlit as st
import streamlit.components.v1 as components


ASSETS = Path(__file__).resolve().parent.parent / "assets"

POSTERS = ASSETS / "posters"
BANNERS = ASSETS / "banners"


def normalizar_titulo(titulo):
    titulo = unicodedata.normalize("NFKD", titulo)
    titulo = titulo.encode("ascii", "ignore").decode()
    titulo = titulo.lower().strip()
    titulo = titulo.replace(".", "")

    excecoes = {
        "duna: parte dois": "duna_2",
        "f1: o filme": "f1"
    }

    return excecoes.get(titulo, titulo.replace(" ", "_"))


def obter_poster(titulo):
    caminho = POSTERS / f"{normalizar_titulo(titulo)}.jpg"
    return caminho if caminho.is_file() else None


def obter_banner(titulo):
    caminho = BANNERS / f"{normalizar_titulo(titulo)}.jpg"
    return caminho if caminho.is_file() else None


@st.cache_data
def imagem_base64(caminho):
    return base64.b64encode(
        Path(caminho).read_bytes()
    ).decode("utf-8")


def aplicar_estilo_streaming():
    st.markdown("""
    <style>

    /* Estilo geral da plataforma */
    .stApp {
        background-color: #141414;
        color: #FFFFFF;
    }

    .block-container {
        max-width: 1600px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Cartão completo: pôster, informações e botão */
    [class*="st-key-stream_card_"] {
        position: relative;
        border-radius: 8px;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }

    [class*="st-key-stream_card_"]:hover {
        transform: scale(1.035);
        box-shadow: 0 8px 24px rgba(0,0,0,0.6);
        z-index: 2;
    }

    [class*="st-key-stream_card_"] > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }

    .stream-card {
        position: relative;
        border-radius: 8px 8px 0 0;
        overflow: hidden;
        background: #1F1F1F;
    }

    @media (prefers-reduced-motion: reduce) {
        [class*="st-key-stream_card_"] { transition: none; }
        [class*="st-key-stream_card_"]:hover { transform: none; }
    }

    .stream-poster {
        width: 100%;
        aspect-ratio: 2 / 3;
        object-fit: cover;
        display: block;
    }

    .stream-placeholder {
        aspect-ratio: 2 / 3;
        background: linear-gradient(135deg, #292929, #111111);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 40px;
    }

    .stream-card-info {
        padding: 12px;
    }

    .stream-card-titulo {
        font-size: 15px;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 5px;
    }

    .stream-card-meta {
        font-size: 12px;
        color: #B3B3B3;
    }

    .stream-section-title {
        font-size: 24px;
        font-weight: 700;
        color: #FFFFFF;
        margin: 28px 0 16px;
    }

    /* Botão integrado ao cartão */
    [class*="st-key-detalhes_"] button {
        background-color: #1F1F1F !important;
        color: #B3B3B3 !important;
        border: none !important;
        border-radius: 0 0 8px 8px !important;
        font-size: 13px;
        font-weight: 600;
        min-height: 42px;
        transition: background-color 0.25s ease,
                    color 0.25s ease;
    }

    [class*="st-key-detalhes_"] button:hover {
        background-color: #303030 !important;
        color: #FFFFFF !important;
    }

    [class*="st-key-detalhes_"] button:active {
        background-color: #E50914 !important;
        color: #FFFFFF !important;
    }

    /* Contêiner externo da janela */
    [data-testid="stDialog"] [data-baseweb="modal-dialog"] {
        background-color: #181818 !important;
        border-radius: 14px !important;
        border: 1px solid #333333 !important;
        box-shadow: 0 20px 80px rgba(0,0,0,0.8);
        overflow: hidden;
    }

    /* Conteúdo interno da janela */
    [data-testid="stDialog"] [role="dialog"] {
        background-color: #181818 !important;
        width: 100% !important;
        max-width: none !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Fundo atrás da janela */
    [data-testid="stDialog"] [data-baseweb="modal"] {
        background-color: rgba(0,0,0,0.75) !important;
        backdrop-filter: blur(5px);
    }

    /* Entrada suave da janela de informações */
    @keyframes stream-dialog-enter {
        from { opacity: 0; transform: scale(0.96); }
        to { opacity: 1; transform: scale(1); }
    }

    @keyframes stream-dialog-backdrop {
        from { background-color: rgba(0,0,0,0); backdrop-filter: blur(0px); }
        to { background-color: rgba(0,0,0,0.75); backdrop-filter: blur(5px); }
    }

    [data-testid="stDialog"] [data-baseweb="modal-dialog"],
    [data-testid="stDialog"] [role="dialog"]:not([data-baseweb="modal-dialog"]):not([data-baseweb="modal-dialog"] *) {
        animation: stream-dialog-enter 300ms ease-out both !important;
    }

    [data-testid="stDialog"] [data-baseweb="modal"] {
        animation: stream-dialog-backdrop 300ms ease-out both !important;
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stDialog"] [data-baseweb="modal-dialog"],
        [data-testid="stDialog"] [role="dialog"],
        [data-testid="stDialog"] [data-baseweb="modal"] {
            animation: none !important;
        }
    }

    [class*="st-key-stream_detalhes_normal_"] {
        animation: stream-dialog-enter 180ms ease-out both;
    }
    @media (prefers-reduced-motion: reduce) {
        [class*="st-key-stream_detalhes_normal_"] { animation: none; }
    }

    .stream-dialog-poster {
        display: block;
        width: 100%;
        height: auto;
        border-radius: 6px;
    }

    /* Botão de fechar */
    [data-testid="stDialog"] button[aria-label="Close"] {
        background-color: transparent !important;
        color: #FFFFFF !important;
        border-radius: 50% !important;
    }

    /* Título do conteúdo na janela */
    .stream-dialog-title {
        font-size: clamp(28px, 4vw, 42px);
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
        margin-bottom: 16px;
    }

    /* Identificação do conteúdo */
    .stream-dialog-label {
        color: #E50914;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2px;
        margin-bottom: 12px;
    }

    /* Metadados do conteúdo */
    .stream-dialog-meta {
        color: #B3B3B3;
        font-size: 15px;
        margin-bottom: 16px;
    }

    /* Etiquetas de gêneros */
    .stream-dialog-genero {
        display: inline-block;
        background-color: #303030;
        color: #DDDDDD;
        padding: 5px 10px;
        border-radius: 4px;
        font-size: 12px;
        margin: 0 6px 6px 0;
    }

    /* Sinopse do conteúdo */
    .stream-dialog-descricao {
        color: #D5D5D5;
        font-size: 16px;
        line-height: 1.7;
    }

    /* Botões de expansão e recolhimento */
    [class*="st-key-expandir_"] button,
    [class*="st-key-recolher_"] button {
        background-color: #252525 !important;
        color: #E5E5E5 !important;
        border: 1px solid #333333 !important;
        border-radius: 6px !important;
        font-weight: 600;
        min-height: 40px;
        transition: all 0.25s ease;
    }

    [class*="st-key-expandir_"] button:hover,
    [class*="st-key-recolher_"] button:hover {
        background-color: #E50914 !important;
        border-color: #E50914 !important;
        color: #FFFFFF !important;
    }

    /* Centralização da imagem expandida */
    .stream-expanded-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 8px 0 16px;
    }

    /* Imagem expandida */
    .stream-expanded-poster {
        display: block;
        max-width: 100%;
        max-height: 70vh;
        width: auto;
        height: auto;
        object-fit: contain;
        border-radius: 8px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        animation: stream-expand 0.3s ease-out;
    }

    /* Animação de expansão */
    @keyframes stream-expand {
        from {
            opacity: 0.4;
            transform: scale(0.92);
        }

        to {
            opacity: 1;
            transform: scale(1);
        }
    }

    /* Acessibilidade */
    @media (prefers-reduced-motion: reduce) {
        .stream-expanded-poster {
            animation: none;
        }
    }

    /* ============================== */
    /* CATÁLOGO                       */
    /* ============================== */

    /* Cabeçalho do catálogo */
    .stream-catalog-header {
        padding: 12px 0 8px;
    }

    .stream-catalog-label {
        color: #E50914;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 3px;
        margin-bottom: 12px;
    }

    .stream-catalog-title {
        color: #FFFFFF;
        font-size: clamp(32px, 4vw, 48px);
        font-weight: 800;
        line-height: 1.1;
        margin-bottom: 12px;
    }

    .stream-catalog-description {
        color: #B3B3B3;
        font-size: 17px;
        margin-bottom: 4px;
    }

    /* Campo de pesquisa */
    .st-key-catalogo_busca [data-baseweb="input"] {
        background-color: #242424 !important;
        border: 1px solid #404040 !important;
        border-radius: 8px !important;
        min-height: 48px;
    }

    /* Seletor de gênero */
    .st-key-catalogo_genero [data-baseweb="select"],
    .st-key-catalogo_genero [data-baseweb="select"] > div {
        background-color: #242424 !important;
        border-color: #404040 !important;
        border-radius: 8px !important;
    }

    .st-key-catalogo_genero [data-baseweb="select"] > div {
        border: 1px solid #404040 !important;
        min-height: 48px;
        color: #FFFFFF !important;
    }

    /* Elementos internos do seletor */
    .st-key-catalogo_genero [data-baseweb="select"] input {
        background-color: transparent !important;
        color: #FFFFFF !important;
    }

    /* Seta do seletor */
    .st-key-catalogo_genero [data-baseweb="select"] svg {
        color: #B3B3B3 !important;
    }

    /* Hover do seletor */
    .st-key-catalogo_genero [data-baseweb="select"] > div:hover {
        border-color: #666666 !important;
    }

    /* Filtros de tipo */
    .st-key-catalogo_tipo [role="radiogroup"] {
        gap: 12px;
    }

    .st-key-catalogo_tipo [role="radiogroup"] label {
        background-color: #262626;
        border: 1px solid transparent;
        border-radius: 24px;
        padding: 10px 26px;
        min-width: 100px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        transition: all 0.2s ease;
    }

    /* Oculta os indicadores visuais, preservando o input e o texto */
    .st-key-catalogo_tipo [role="radiogroup"] label {
        position: relative;
        gap: 0 !important;
    }

    .st-key-catalogo_tipo [role="radiogroup"] label > :not(input):not(:has(input)):not(:has(p)):not(p) {
        display: none !important;
    }

    .st-key-catalogo_tipo [role="radiogroup"] label input[type="radio"] {
        position: absolute !important;
        opacity: 0 !important;
        width: 1px !important;
        height: 1px !important;
        margin: 0 !important;
    }

    /* Remove o indicador quando ele envolve o input */
    .st-key-catalogo_tipo [role="radiogroup"] label > :has(input):not(:has(p)) {
        position: absolute !important;
        width: 1px !important;
        height: 1px !important;
        padding: 0 !important;
        margin: 0 !important;
        overflow: hidden !important;
        opacity: 0 !important;
    }

    .st-key-catalogo_tipo [role="radiogroup"] label::before,
    .st-key-catalogo_tipo [role="radiogroup"] label::after {
        content: none !important;
    }

    .st-key-catalogo_tipo [role="radiogroup"] label > :has(p) {
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Centralização do texto dos filtros */
    .st-key-catalogo_tipo [role="radiogroup"] label p {
        margin: 0 !important;
        font-weight: 600;
    }

    /* Hover dos filtros */
    .st-key-catalogo_tipo [role="radiogroup"] label:hover {
        background-color: #383838;
    }

    /* Filtro selecionado */
    .st-key-catalogo_tipo [role="radiogroup"] label:has(input:checked) {
        background-color: #E50914;
        border-color: #E50914;
    }

    /* Navegação por teclado */
    .st-key-catalogo_tipo [role="radiogroup"] label:focus-within {
        outline: 2px solid #FFFFFF;
        outline-offset: 2px;
    }

    .stream-episode-row {
        display: flex; align-items: center; gap: 16px;
        padding: 15px 12px; border-bottom: 1px solid #383838;
        border-radius: 5px; transition: background 180ms ease;
    }
    .stream-episode-row:hover { background: #292929; }
    .stream-episode-number { color: #aaa; font-size: 1.3rem; min-width: 28px; text-align: center; }
    .stream-episode-title { flex: 1; font-weight: 600; color: #fff; }
    .stream-episode-duration { color: #aaa; white-space: nowrap; font-size: .9rem; }
    </style>
    """, unsafe_allow_html=True)


def instalar_transicoes_dialogo():
    components.html("""
    <script>
    (() => {
        const win = window.parent;
        const doc = win.document;
        if (win.__streamhubDialogCleanup) win.__streamhubDialogCleanup();
        let replay = false;
        let pending = false;
        let timer;
        function intercept(event) {
            if (replay || win.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
            const modal = doc.querySelector('[data-testid="stDialog"]');
            if (!modal) return;
            const target = event.target;
            const panel = modal.querySelector('[data-baseweb="modal-dialog"]') || modal.querySelector('[role="dialog"]');
            if (!panel) return;
            const button = target.closest?.('button');
            const toggle = button?.closest('[class*="st-key-expandir_"], [class*="st-key-recolher_"]');
            const close = button?.matches('[aria-label="Close"], [aria-label="Close dialog"]');
            const escape = event.type === 'keydown' && event.key === 'Escape';
            const outside = event.type === 'click' && modal.contains(target) && !panel.contains(target) && !button;
            if (event.type === 'keydown' ? !escape : !(toggle || close || outside)) return;
            event.preventDefault();
            event.stopImmediatePropagation();
            if (pending) return;
            pending = true;
            const content = toggle ? (panel.querySelector('[class*="st-key-stream_detalhes_normal_"]') || panel.querySelector('[class*="st-key-stream_detalhes_expandido_"]') || panel) : panel;
            const duration = toggle ? 150 : 300;
            const anim = content.animate([{opacity:1, scale:'1'}, {opacity:0, scale:'0.96'}], {duration, easing:'ease-in', fill:'forwards'});
            const backdrop = !toggle && modal.querySelector('[data-baseweb="modal"]');
            const bg = backdrop ? backdrop.animate([{opacity:1},{opacity:0}], {duration:300,fill:'forwards'}) : null;
            timer = win.setTimeout(() => {
                replay = true;
                try {
                    if (escape) target.dispatchEvent(new win.KeyboardEvent('keydown', {key:'Escape', code:'Escape', bubbles:true, cancelable:true}));
                    else if (button) button.click();
                    else target.dispatchEvent(new win.MouseEvent('click', {bubbles:true,cancelable:true}));
                } finally {
                    replay = false;
                    pending = false;
                    // Mantém o último quadro até o Streamlit substituir a janela.
                    win.setTimeout(() => { anim.cancel(); bg?.cancel(); }, 700);
                }
            }, duration);
        }
        doc.addEventListener('click', intercept, true);
        doc.addEventListener('keydown', intercept, true);
        win.__streamhubDialogCleanup = () => {
            win.clearTimeout(timer);
            doc.removeEventListener('click', intercept, true);
            doc.removeEventListener('keydown', intercept, true);
        };
    })();
    </script>
    """, height=0, width=0)


@st.dialog("Detalhes do conteúdo", width="large")
def mostrar_detalhes(conteudo):
    titulo = conteudo["titulo"]
    poster = obter_poster(titulo)

    tipo = "Filme" if conteudo["tipo"] == "filme" else "Série"
    ano = conteudo.get("ano_lancamento", "")
    duracao = conteudo.get("duracao_minutos")
    generos = conteudo.get("generos", [])

    # Controle da expansão da imagem
    chave_expansao = f"poster_expandido_{normalizar_titulo(titulo)}"

    if chave_expansao not in st.session_state:
        st.session_state[chave_expansao] = False

    def alternar_imagem():
        st.session_state[chave_expansao] = (
            not st.session_state[chave_expansao]
        )

    # Visualização expandida
    if poster and st.session_state[chave_expansao]:

        with st.container(key=f"stream_detalhes_expandido_{conteudo['id_conteudo']}"):
            st.markdown(
                f'<div class="stream-dialog-title">'
                f'{escape(titulo)}</div>',
                unsafe_allow_html=True
            )

            imagem = imagem_base64(str(poster))

            st.markdown(
                f'<div class="stream-expanded-container">'
                f'<img class="stream-expanded-poster" '
                f'src="data:image/jpeg;base64,{imagem}" '
                f'alt="{escape(titulo)}">'
                f'</div>',
                unsafe_allow_html=True
            )

            st.button(
                "Recolher imagem",
                icon=":material/fullscreen_exit:",
                key=f"recolher_{chave_expansao}",
                use_container_width=True,
                on_click=alternar_imagem
            )

        return

    with st.container(key=f"stream_detalhes_normal_{conteudo['id_conteudo']}"):
        # Busca os metadados complementares
        metadados = METADADOS.get(titulo, {})

        descricao = (
            metadados.get("sinopse")
            or conteudo.get("descricao")
            or "Sinopse ainda não disponível."
        )

        elenco = metadados.get("elenco", [])
        direcao = metadados.get("direcao")
        criacao = metadados.get("criacao")

        # Informações básicas
        info = [tipo, str(ano)]

        if duracao:
            horas, minutos = divmod(int(duracao), 60)
            info.append(f"{horas}h {minutos}min")

        meta = " · ".join(info)

        coluna_poster, coluna_info = st.columns([1, 2])

        with coluna_poster:
            if poster:
                imagem = imagem_base64(str(poster))
                st.markdown(
                    f'<img class="stream-dialog-poster" '
                    f'src="data:image/jpeg;base64,{imagem}" '
                    f'alt="{escape(titulo, quote=True)}">',
                    unsafe_allow_html=True
                )

                st.button(
                    "Expandir imagem",
                    icon=":material/fullscreen:",
                    key=f"expandir_{chave_expansao}",
                    use_container_width=True,
                    on_click=alternar_imagem
                )

            else:
                st.markdown(
                    '<div class="stream-placeholder">🎬</div>',
                    unsafe_allow_html=True
                )

        with coluna_info:

            # Identificação e título
            st.markdown(
                f'<div class="stream-dialog-label">'
                f'STREAMHUB · {tipo.upper()}</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="stream-dialog-title">'
                f'{escape(titulo)}</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="stream-dialog-meta">'
                f'{escape(meta)}</div>',
                unsafe_allow_html=True
            )

            # Gêneros
            if generos:
                if isinstance(generos, str):
                    generos = generos.split(" · ")

                etiquetas = "".join(
                    f'<span class="stream-dialog-genero">'
                    f'{escape(genero)}</span>'
                    for genero in generos
                )

                st.markdown(
                    etiquetas,
                    unsafe_allow_html=True
                )

            # Sinopse
            st.markdown("### Sinopse")

            st.markdown(
                f'<div class="stream-dialog-descricao">'
                f'{escape(descricao)}</div>',
                unsafe_allow_html=True
            )

            st.divider()

            # Elenco
            if elenco:
                st.markdown(
                    "**Elenco:** " + ", ".join(elenco)
                )

            # Direção dos filmes
            if direcao:
                st.markdown(f"**Direção:** {direcao}")

            # Criação das séries
            if criacao:
                st.markdown(f"**Criação:** {criacao}")

            if conteudo["tipo"] == "serie":
                try:
                    episodios = consultar_catalogo(
                        f'/conteudos/{conteudo["id_conteudo"]}/episodios',
                        st.session_state.get("token"), MODO_MOCK
                    )
                except ErroAPI as erro:
                    st.error(f"Erro ao carregar episódios: {erro}")
                    return
                temporadas = sorted({ep["temporada"] for ep in episodios})
                st.markdown(f"**Episódios disponíveis:** {len(episodios)}")
                st.markdown(f"**Temporadas disponíveis:** {len(temporadas)}")

        if conteudo["tipo"] == "serie":
            st.divider()
            mostrar_episodios(conteudo["id_conteudo"], episodios)


def mostrar_episodios(id_serie, episodios):
    st.markdown("### Episódios")
    if not episodios:
        st.caption("Nenhum episódio disponível no momento.")
        return

    temporadas = sorted({ep["temporada"] for ep in episodios})
    temporada = st.selectbox(
        "Temporada", temporadas,
        format_func=lambda numero: f"Temporada {numero}",
        key=f"stream_temporada_{id_serie}"
    )
    selecionados = sorted(
        (ep for ep in episodios if ep["temporada"] == temporada),
        key=lambda ep: ep["episodio"]
    )
    st.caption(f"{len(selecionados)} episódio(s) disponível(is)")
    linhas = []
    for ep in selecionados:
        duracao = ep.get("duracao_minutos")
        tempo = f"{duracao} min" if duracao is not None else "—"
        linhas.append(
            '<div class="stream-episode-row">'
            f'<span class="stream-episode-number">{escape(str(ep["episodio"]))}</span>'
            f'<span class="stream-episode-title">{escape(ep["titulo"])}</span>'
            f'<span class="stream-episode-duration">{escape(tempo)}</span>'
            '</div>'
        )
    st.markdown("".join(linhas), unsafe_allow_html=True)


def mostrar_cartao(conteudo, prefixo="catalogo"):
    titulo = conteudo["titulo"]
    poster = obter_poster(titulo)

    tipo = "Filme" if conteudo["tipo"] == "filme" else "Série"
    ano = conteudo.get("ano_lancamento", "")

    if poster:
        imagem = imagem_base64(str(poster))

        capa = (
            f'<img class="stream-poster" '
            f'src="data:image/jpeg;base64,{imagem}" '
            f'alt="{escape(titulo)}">'
        )
    else:
        capa = '<div class="stream-placeholder">🎬</div>'

    chave_cartao = f"stream_card_{prefixo}_{conteudo['id_conteudo']}"

    with st.container(key=chave_cartao):
        st.markdown(f"""
        <div class="stream-card">
            {capa}
            <div class="stream-card-info">
                <div class="stream-card-titulo">
                    {escape(titulo)}
                </div>
                <div class="stream-card-meta">
                    {tipo} · {escape(str(ano))}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Mais informações",
            icon=":material/info:",
            key=f"detalhes_{prefixo}_{conteudo['id_conteudo']}",
            use_container_width=True
        ):
            mostrar_detalhes(conteudo)


def mostrar_fileira(titulo, conteudos, quantidade=6):
    if not conteudos:
        return

    st.markdown(
        f'<div class="stream-section-title">{escape(titulo)}</div>',
        unsafe_allow_html=True
    )

    colunas = st.columns(quantidade, gap="medium")

    for coluna, conteudo in zip(colunas, conteudos[:quantidade]):
        with coluna:
            mostrar_cartao(
                conteudo,
                prefixo=normalizar_titulo(titulo)
            )