import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import altair as alt

from components.login import mostrar_login
from components.usuarios import mostrar_usuarios
from components.catalogo import mostrar_catalogo
from components.assinaturas import mostrar_assinaturas
from components.historico import mostrar_historico

from api.api_client import fazer_requisicao, ErroAPI
from components.inicio import mostrar_inicio


@st.cache_data(ttl=30)
def carregar_indicadores(token):
    return fazer_requisicao(
        metodo="GET",
        endpoint="/indicadores",
        token=token
    )


# CONFIGURAÇÃO DA PÁGINA


st.set_page_config(
    page_title="StreamHub | Administração",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)



# PALETA


COR_PRIMARIA = "#E50914"
COR_FUNDO = "#0E1117"
COR_SUPERFICIE = "#171B26"
COR_SUPERFICIE_2 = "#1E2331"
COR_BORDA = "#2A3042"
COR_TEXTO = "#F5F6F8"
COR_TEXTO_SUAVE = "#9AA3B5"



# ESTILIZAÇÃO GLOBAL


st.markdown(f"""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {{
    font-family: 'Inter', sans-serif;
}}

/* Área principal */
.block-container {{
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}}

/* Esconde elementos padrão do Streamlit */
#MainMenu, footer {{
    visibility: hidden;
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

/* ---------- Barra lateral ---------- */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #131722 0%, #0F121B 100%);
    border-right: 1px solid {COR_BORDA};
}}

[data-testid="stSidebar"] > div:first-child {{
    padding-top: 1.5rem;
}}

.marca {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 4px 4px 0 4px;
}}

.marca-icone {{
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: linear-gradient(135deg, {COR_PRIMARIA}, #9B0A12);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    box-shadow: 0 6px 18px rgba(229, 9, 20, 0.35);
}}

.marca-nome {{
    font-size: 20px;
    font-weight: 800;
    color: {COR_TEXTO};
    line-height: 1.1;
}}

.marca-sub {{
    font-size: 12px;
    color: {COR_TEXTO_SUAVE};
}}

.rotulo-menu {{
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: {COR_TEXTO_SUAVE};
    margin: 8px 0 6px 4px;
}}

/* Menu de navegação (radio estilizado como itens de menu) */
[data-testid="stSidebar"] [role="radiogroup"] {{
    gap: 4px;
}}

[data-testid="stSidebar"] [role="radiogroup"] label {{
    padding: 10px 14px;
    border-radius: 10px;
    border: 1px solid transparent;
    width: 100%;
    cursor: pointer;
    transition: all 0.15s ease;
}}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {{
    background-color: {COR_SUPERFICIE_2};
}}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: linear-gradient(90deg, rgba(229,9,20,0.18), rgba(229,9,20,0.04));
    border-color: rgba(229, 9, 20, 0.45);
}}

[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{
    display: none;
}}

[data-testid="stSidebar"] [role="radiogroup"] label p {{
    font-weight: 600;
    font-size: 15px;
}}

/* ---------- Títulos ---------- */
h1, h2, h3 {{
    font-weight: 800 !important;
    letter-spacing: -0.02em;
}}

/* ---------- Cabeçalho da página ---------- */
.hero {{
    position: relative;
    overflow: hidden;
    padding: 32px 36px;
    border-radius: 20px;
    border: 1px solid {COR_BORDA};
    background:
        radial-gradient(circle at 90% 0%, rgba(229, 9, 20, 0.28), transparent 45%),
        linear-gradient(135deg, {COR_SUPERFICIE} 0%, #121521 100%);
    margin-bottom: 28px;
}}

.hero-tag {{
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: {COR_PRIMARIA};
    background: rgba(229, 9, 20, 0.12);
    border: 1px solid rgba(229, 9, 20, 0.35);
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 14px;
}}

.hero-titulo {{
    font-size: 38px;
    font-weight: 800;
    color: {COR_TEXTO};
    margin: 0 0 6px 0;
    letter-spacing: -0.03em;
}}

.hero-texto {{
    font-size: 16px;
    color: {COR_TEXTO_SUAVE};
    margin: 0;
    max-width: 640px;
}}

/* ---------- Cartões de indicadores ---------- */
.kpi {{
    position: relative;
    overflow: hidden;
    background: {COR_SUPERFICIE};
    border: 1px solid {COR_BORDA};
    border-radius: 16px;
    padding: 22px 22px 20px 22px;
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}}

.kpi:hover {{
    transform: translateY(-3px);
    border-color: rgba(229, 9, 20, 0.5);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35);
}}

.kpi::before {{
    content: "";
    position: absolute;
    top: 0; left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, {COR_PRIMARIA}, transparent);
}}

.kpi-topo {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}}

.kpi-rotulo {{
    font-size: 13px;
    font-weight: 600;
    color: {COR_TEXTO_SUAVE};
    text-transform: uppercase;
    letter-spacing: 0.06em;
}}

.kpi-icone {{
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: rgba(229, 9, 20, 0.12);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
}}

.kpi-valor {{
    font-size: 36px;
    font-weight: 800;
    color: {COR_TEXTO};
    line-height: 1.1;
    letter-spacing: -0.02em;
}}

.kpi-detalhe {{
    margin-top: 8px;
    font-size: 13px;
    color: {COR_TEXTO_SUAVE};
}}

/* ---------- Seções ---------- */
.secao-titulo {{
    font-size: 22px;
    font-weight: 800;
    color: {COR_TEXTO};
    margin: 0;
}}

.secao-sub {{
    font-size: 14px;
    color: {COR_TEXTO_SUAVE};
    margin: 2px 0 14px 0;
}}

/* Containers com borda */
[data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 16px !important;
    border-color: {COR_BORDA} !important;
    background-color: {COR_SUPERFICIE};
}}

/* ---------- Ranking ---------- */
.rank-item {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px 14px;
    border-radius: 12px;
    background: {COR_SUPERFICIE_2};
    border: 1px solid transparent;
    margin-bottom: 8px;
    transition: border-color 0.15s ease;
}}

.rank-item:hover {{
    border-color: rgba(229, 9, 20, 0.4);
}}

.rank-pos {{
    min-width: 32px;
    height: 32px;
    border-radius: 9px;
    background: rgba(229, 9, 20, 0.14);
    color: {COR_PRIMARIA};
    font-weight: 800;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
}}

.rank-nome {{
    flex: 1;
    font-weight: 600;
    color: {COR_TEXTO};
    font-size: 14px;
}}

.rank-valor {{
    font-weight: 700;
    color: {COR_TEXTO_SUAVE};
    font-size: 13px;
}}

/* ---------- Componentes gerais ---------- */
.stButton > button {{
    border-radius: 10px;
    font-weight: 600;
    padding: 0.5rem 1.1rem;
    transition: all 0.2s ease;
}}

.stButton > button:hover {{
    border-color: {COR_PRIMARIA};
    color: {COR_PRIMARIA};
    transform: translateY(-1px);
}}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input {{
    border-radius: 10px;
}}

[data-testid="stAlert"] {{
    border-radius: 12px;
}}

[data-testid="stDataFrame"] {{
    border-radius: 12px;
    overflow: hidden;
}}

hr {{
    border-color: {COR_BORDA};
}}

</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------
# AUTENTICAÇÃO
# ----------------------------------------------------

token = st.session_state.get("token")

if not token:
    
    mostrar_login()
    st.stop()

try:
    usuario_atual = fazer_requisicao(
        metodo="GET",
        endpoint="/auth/me",
        token=token
    )

    st.session_state["usuario"] = usuario_atual
    st.session_state["autenticado"] = True

except ErroAPI as erro:

    if erro.status_code == 401:
        st.session_state.clear()
        st.warning("Sua sessão expirou. Faça login novamente.")
        mostrar_login()
        st.stop()

    st.error(str(erro))
    st.stop()

except Exception as erro:
    st.error(f"Erro ao validar sua sessão: {erro}")
    st.stop()


# FUNÇÕES AUXILIARES DE INTERFACE


def formatar_numero(valor):
    """Formata inteiros no padrão brasileiro (1.234)."""
    try:
        return f"{int(valor):,}".replace(",", ".")
    except (TypeError, ValueError):
        return str(valor)


def cabecalho_pagina(tag, titulo, texto):
    st.markdown(f"""
    <div class="hero">
        <span class="hero-tag">{tag}</span>
        <h1 class="hero-titulo">{titulo}</h1>
        <p class="hero-texto">{texto}</p>
    </div>
    """, unsafe_allow_html=True)


def cartao_indicador(icone, rotulo, valor, detalhe):
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-topo">
            <span class="kpi-rotulo">{rotulo}</span>
            <span class="kpi-icone">{icone}</span>
        </div>
        <div class="kpi-valor">{valor}</div>
        <div class="kpi-detalhe">{detalhe}</div>
    </div>
    """, unsafe_allow_html=True)


def titulo_secao(titulo, subtitulo):
    st.markdown(f"""
    <p class="secao-titulo">{titulo}</p>
    <p class="secao-sub">{subtitulo}</p>
    """, unsafe_allow_html=True)



# BARRA LATERAL


papel = usuario_atual["papel"]

if papel == "admin":
    with st.sidebar:

        st.markdown(f"""
        <div class="marca">
            <div class="marca-icone">🎬</div>
            <div>
                <div class="marca-nome">StreamHub</div>
                <div class="marca-sub">{"Painel administrativo" if papel == "admin" else "Área do assinante"}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.divider()

        if papel == "admin":
            st.markdown('<div class="rotulo-menu">NAVEGAÇÃO</div>', unsafe_allow_html=True)
            pagina = st.radio(
                "Menu principal",
                ["Visão geral", "Usuários", "Catálogo", "Assinaturas", "Histórico"],
                label_visibility="collapsed"
            )

        st.divider()

        st.caption("Sistema de gerenciamento")
        st.caption("Projeto acadêmico • 2026")

        st.divider()

        st.caption(f"Conectado como: **{usuario_atual['nome']}**")
        st.caption(
            "Administrador"
            if usuario_atual["papel"] == "admin"
            else "Usuário"
        )

        if st.button("Sair", use_container_width=True):
            st.session_state.clear()
            st.rerun()



# Navegação superior exclusiva do assinante
if papel != "admin":
    st.session_state.setdefault("pagina_assinante", "Área do assinante")

    def navegar_assinante(destino):
        if st.session_state["pagina_assinante"] != destino:
            st.session_state["pagina_assinante"] = destino

    pagina = st.session_state["pagina_assinante"]

    st.markdown("""
    <style>
    .block-container:has(.st-key-nav_assinante) {
        max-width: 100% !important;
        padding-top: 0 !important;
    }
    /* O cabeçalho nativo não intercepta os cliques na navegação. */
    [data-testid="stAppViewContainer"]:has(.st-key-nav_assinante) [data-testid="stHeader"],
    body:has(.st-key-nav_assinante) [data-testid="stHeader"] {
        pointer-events: none !important;
        background: transparent !important;
        border: none !important;
    }
    body:has(.st-key-nav_assinante) [data-testid="stHeader"] button,
    body:has(.st-key-nav_assinante) [data-testid="stHeader"] a {
        pointer-events: auto !important;
    }
    /* A barra permanece no fluxo da página. */
    .st-key-nav_assinante,
    [data-testid="stVerticalBlockBorderWrapper"]:has(> .st-key-nav_assinante),
    [data-testid="stLayoutWrapper"]:has(> .st-key-nav_assinante) {
        position: relative !important;
        top: auto !important;
        z-index: 100;
        background: #141414 !important;
        border-radius: 0 !important;
    }
    body:has(.st-key-conteudo_assinante_home) [data-testid="stHeader"] {
        background-color: transparent !important;
        background-image: none !important;
    }
    body:has(.st-key-conteudo_assinante_home) .st-key-nav_assinante,
    body:has(.st-key-conteudo_assinante_home) [data-testid="stVerticalBlockBorderWrapper"]:has(> .st-key-nav_assinante),
    body:has(.st-key-conteudo_assinante_home) [data-testid="stLayoutWrapper"]:has(> .st-key-nav_assinante) {
        background: transparent !important;
    }
    /* Compensa a diferença de 24px entre as margens da Home e do catálogo. */
    .block-container:has(.st-key-conteudo_assinante_catalogo) .st-key-nav_assinante {
        margin-left: -24px !important;
    }
    .st-key-nav_assinante {
        padding: 4px 0 4px 48px;
        margin-top: 28px;
        border: none !important;
    }
    body:has(.st-key-nav_assinante) [data-testid="stSidebar"],
    body:has(.st-key-nav_assinante) [data-testid="stSidebarCollapsedControl"],
    body:has(.st-key-nav_assinante) [data-testid="collapsedControl"] {
        display: none !important;
    }
    .st-key-nav_assinante {
        padding-left: 0 !important;
        padding-right: 0 !important;
    }
    .block-container:has(.st-key-conteudo_assinante_catalogo) .st-key-nav_assinante {
        margin-right: -24px !important;
    }
    .st-key-nav_assinante [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr) 100px 100px minmax(0, 1fr);
        gap: 12px !important;
        align-items: center;
    }
    .st-key-nav_assinante [data-testid="stColumn"] {
        width: auto !important;
        min-width: 0 !important;
    }
    .st-key-nav_assinante [data-testid="stColumn"]:last-child {
        justify-self: end;
    }
    .st-key-nav_assinante [data-testid="stPopover"] button {
        border-radius: 50% !important;
        border: 1px solid #555 !important;
        color: white !important;
        width: 42px !important;
        padding: 0 !important;
    }
    .st-key-nav_assinante [data-testid="stPopover"] button > div:last-child svg {
        display: none;
    }
    body:has(.st-key-nav_assinante) [data-testid="stPopoverBody"] {
        background: #202020 !important;
        border-radius: 10px !important;
        animation: streamhub-entrada-pagina 180ms ease-out;
    }
    .st-key-sair_assinante button {
        background: #E50914 !important;
        color: white !important;
        border: none !important;
        border-radius: 6px !important;
    }
    .st-key-sair_assinante button:hover { background: #B20710 !important; }
    @media (max-width: 600px) {
        .st-key-nav_assinante [data-testid="stHorizontalBlock"] { gap: 2px !important; }
        .st-key-nav_assinante .stream-nav-marca { font-size: 13px; letter-spacing: 0; }
        .st-key-nav_assinante button { padding: 4px !important; }
    }
    .st-key-nav_assinante button {
        width: auto !important;
        padding: 6px 12px !important;
    }
    .stream-nav-marca {
        color: #E50914;
        font-size: 22px;
        font-weight: 800;
        letter-spacing: 1px;
        line-height: 42px;
        white-space: nowrap;
    }
    .st-key-nav_assinante button {
        background: transparent !important;
        color: #B3B3B3 !important;
        border: none !important;
        border-bottom: 3px solid transparent !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        transform: none !important;
        min-height: 42px;
    }
    .st-key-nav_assinante button:hover {
        color: #FFFFFF !important;
    }
    .st-key-nav_assinante button[kind="primary"] {
        color: #FFFFFF !important;
        border-bottom-color: transparent !important;
    }
    .st-key-nav_assinante:not([data-stream-indicator]) button[kind="primary"] { border-bottom-color: #E50914 !important; }
    .st-key-nav_assinante button:focus-visible {
        outline: 2px solid #FFFFFF;
        outline-offset: 2px;
    }
    /* Dimensões idênticas nos estados ativo e inativo. */
    .st-key-nav_assinante .st-key-nav_home button,
    .st-key-nav_assinante .st-key-nav_catalogo button {
        width: 100% !important;
        box-sizing: border-box !important;
        font-weight: 500 !important;
        padding: 6px 12px !important;
        justify-content: center !important;
    }
    .st-key-nav_assinante .st-key-nav_home button p,
    .st-key-nav_assinante .st-key-nav_catalogo button p {
        font-weight: 500 !important;
    }
    @media (max-width: 600px) {
        .st-key-nav_assinante [data-testid="stHorizontalBlock"] {
            grid-template-columns: minmax(0, 1fr) 65px 75px minmax(0, 1fr);
        }
    }
    /* A animação começa quando o contêiner da nova aba é montado. */
    @keyframes streamhub-entrada-pagina {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    .st-key-conteudo_assinante_home {
        animation: streamhub-entrada-pagina 550ms ease-out;
    }
    .st-key-conteudo_assinante_catalogo:not([data-stream-ready]) {
        opacity: 0;
        animation: streamhub-catalogo-fallback 300ms ease-out 400ms forwards;
    }
    @keyframes streamhub-catalogo-fallback { to { opacity: 1; } }
    .st-key-conteudo_assinante_catalogo[data-stream-ready] {
        animation: streamhub-entrada-pagina 300ms ease-out;
    }
    @media (prefers-reduced-motion: reduce) {
        .st-key-conteudo_assinante_home,
        .st-key-conteudo_assinante_catalogo { animation: none !important; opacity: 1 !important; }
    }
    </style>
    """, unsafe_allow_html=True)

    with st.container(key="nav_assinante"):
        marca, home, catalogo, perfil = st.columns([2, 1, 1, 2], gap="small")
        with marca:
            st.markdown('<div class="stream-nav-marca">STREAMHUB</div>', unsafe_allow_html=True)
        with home:
            st.button(
                "Home", key="nav_home", use_container_width=True,
                type="primary" if pagina == "Área do assinante" else "secondary",
                on_click=navegar_assinante, args=("Área do assinante",)
            )
        with catalogo:
            st.button(
                "Catálogo", key="nav_catalogo", use_container_width=True,
                type="primary" if pagina == "Catálogo" else "secondary",
                on_click=navegar_assinante, args=("Catálogo",)
            )
        with perfil:
            with st.popover(":material/account_circle:", help="Perfil do usuário"):
                st.text(usuario_atual["nome"])
                st.caption(f"Papel: {usuario_atual['papel']}")
                st.divider()
                if st.button("Sair", icon=":material/logout:", key="sair_assinante", use_container_width=True):
                    st.session_state.clear()
                    st.rerun()


# VISÃO GERAL


if pagina == "Visão geral":

    cabecalho_pagina(
        "PAINEL ADMINISTRATIVO",
        "Visão geral",
        "Bem-vindo ao StreamHub! Acompanhe os principais "
        "indicadores da plataforma em tempo real."
    )

    try:

        indicadores = carregar_indicadores(
            st.session_state["token"]
        )

        total_conteudos = (
            indicadores["total_filmes"]
            + indicadores["total_series"]
        )

        # ----------------------------------------------------
        # INDICADORES
        # ----------------------------------------------------

        col1, col2, col3, col4 = st.columns(4, gap="medium")

        with col1:
            cartao_indicador(
                "👥",
                "Usuários",
                formatar_numero(indicadores["total_usuarios"]),
                "Total de usuários registrados"
            )

        with col2:
            cartao_indicador(
                "🎬",
                "Conteúdos",
                formatar_numero(total_conteudos),
                f'{formatar_numero(indicadores["total_filmes"])} filmes · '
                f'{formatar_numero(indicadores["total_series"])} séries'
            )

        with col3:
            cartao_indicador(
                "▶️",
                "Reproduções",
                formatar_numero(indicadores["total_reproducoes"]),
                "Total de reproduções registradas"
            )

        with col4:
            cartao_indicador(
                "💳",
                "Assinaturas ativas",
                formatar_numero(indicadores["assinaturas_ativas"]),
                "Assinaturas atualmente ativas"
            )

        st.write("")
        st.write("")

        # ----------------------------------------------------
        # RANKING
        # ----------------------------------------------------

        top_conteudos = indicadores["top_conteudos"]

        titulo_secao(
            "Conteúdos mais reproduzidos",
            "Ranking dos conteúdos com maior número de reproduções."
        )

        if top_conteudos:

            df = pd.DataFrame(top_conteudos)

            df = df.rename(columns={
                "titulo": "Conteúdo",
                "total_reproducoes": "Reproduções"
            })

            df = df[["Conteúdo", "Reproduções"]]
            df = df.sort_values("Reproduções", ascending=False)

            col_grafico, col_lista = st.columns([3, 2], gap="large")

            with col_grafico:

                with st.container(border=True):

                    grafico = (
                        alt.Chart(df)
                        .mark_bar(
                            cornerRadiusTopRight=8,
                            cornerRadiusBottomRight=8,
                            color=COR_PRIMARIA,
                            size=22
                        )
                        .encode(
                            x=alt.X(
                                "Reproduções:Q",
                                title=None,
                                axis=alt.Axis(
                                    grid=True,
                                    gridColor=COR_BORDA,
                                    labelColor=COR_TEXTO_SUAVE,
                                    domain=False,
                                    tickMinStep=1
                                )
                            ),
                            y=alt.Y(
                                "Conteúdo:N",
                                sort="-x",
                                title=None,
                                axis=alt.Axis(
                                    labelColor=COR_TEXTO,
                                    labelLimit=220,
                                    domain=False,
                                    ticks=False
                                )
                            ),
                            tooltip=["Conteúdo", "Reproduções"]
                        )
                        .properties(height=max(260, 48 * len(df)))
                        .configure(background="transparent")
                        .configure_view(strokeWidth=0)
                    )

                    st.altair_chart(grafico, use_container_width=True)

            with col_lista:

                with st.container(border=True):

                    st.markdown("**🏆 Top conteúdos**")

                    for posicao, linha in enumerate(
                        df.itertuples(index=False), start=1
                    ):
                        st.markdown(f"""
                        <div class="rank-item">
                            <div class="rank-pos">{posicao}</div>
                            <div class="rank-nome">{linha[0]}</div>
                            <div class="rank-valor">
                                {formatar_numero(linha[1])} ▶
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

        else:

            st.info(
                "Ainda não existem conteúdos cadastrados."
            )

    except ErroAPI as e:

        st.error(str(e))

    except Exception as e:

        st.error(
            f"Não foi possível carregar a visão geral: {e}"
        )



# DEMAIS PÁGINAS


elif pagina == "Usuários":

    mostrar_usuarios()

elif pagina == "Catálogo":

    if papel == "admin":
        mostrar_catalogo(papel)
    else:
        with st.container(key="conteudo_assinante_catalogo"):
            mostrar_catalogo(papel)

elif pagina == "Assinaturas":

    mostrar_assinaturas()

elif pagina == "Histórico":

    mostrar_historico()

elif pagina == "Área do assinante":

    with st.container(key="conteudo_assinante_home"):
        mostrar_inicio(usuario_atual)

# Botão flutuante exclusivo do assinante.
if papel != "admin":
    # Instala o JavaScript depois do conteúdo, sem deslocar o banner.
    from components.visual_streaming import instalar_transicoes_dialogo
    instalar_transicoes_dialogo()
    components.html("""
    <script>
    (() => {
        const win = window.parent;
        const doc = win.document;
        // Observa os controles reais, não apenas os contêineres vazios.
        // Mantém o observador entre reruns do Streamlit.
        if (win.__streamhubCatalogFade) win.__streamhubCatalogFade.disconnect();
        {
            const selector = '.st-key-conteudo_assinante_catalogo';
            let catalog = null;
            let frame = 0;
            let readyTimer = 0;
            let fallbackTimer = 0;
            function reveal(target) {
                if (target?.isConnected && !target.hasAttribute('data-stream-ready')) {
                    target.setAttribute('data-stream-ready', 'true');
                }
            }
            function scan() {
                frame = 0;
                const current = doc.querySelector(selector);
                if (current !== catalog) {
                    win.clearTimeout(readyTimer);
                    win.clearTimeout(fallbackTimer);
                    readyTimer = 0;
                    catalog = current;
                    if (current) fallbackTimer = win.setTimeout(() => reveal(current), 400);
                }
                updateIndicator();
                if (!catalog || catalog.hasAttribute('data-stream-ready')) return;
                const search = catalog.querySelector('[data-testid="stTextInput"] input');
                const genre = catalog.querySelector('[data-testid="stSelectbox"] [data-baseweb="select"]');
                const radios = [...catalog.querySelectorAll('[data-testid="stRadio"] input[type="radio"]')];
                const card = catalog.querySelector('.stream-card');
                const fresh = el => el && !el.closest('[data-stale="true"]');
                if (fresh(search) && fresh(genre) && radios.length >= 3 && radios.every(fresh) && fresh(card)) {
                    const target = catalog;
                    if (!readyTimer) readyTimer = win.setTimeout(() => { readyTimer = 0; reveal(target); }, 32);
                } else {
                    win.clearTimeout(readyTimer);
                    readyTimer = 0;
                }
            }
            function updateIndicator() {
                const nav = doc.querySelector('.st-key-nav_assinante');
                const active = nav?.querySelector('.st-key-nav_home button[kind="primary"], .st-key-nav_catalogo button[kind="primary"]');
                if (!active) return;
                let line = nav.querySelector('.stream-sliding-indicator');
                const rect = active.getBoundingClientRect();
                const base = nav.getBoundingClientRect();
                const width = Math.min(70, rect.width - 8);
                const x = rect.left - base.left + (rect.width - width) / 2;
                const y = rect.bottom - base.top - 3;
                if (!line) {
                    line = doc.createElement('span');
                    line.className = 'stream-sliding-indicator';
                    line.setAttribute('aria-hidden', 'true');
                    line.style.cssText = 'position:absolute;height:3px;background:#E50914;pointer-events:none;z-index:101;';
                    nav.appendChild(line);
                    if (win.__streamhubIndicatorX != null) {
                        line.style.left = win.__streamhubIndicatorX + 'px';
                        line.style.top = y + 'px';
                        line.style.width = width + 'px';
                        line.getBoundingClientRect();
                    }
                }
                const reduced = win.matchMedia('(prefers-reduced-motion: reduce)').matches;
                line.style.transition = reduced ? 'none' : 'left 350ms ease-in-out,width 350ms ease-in-out';
                line.style.left = x + 'px';
                win.__streamhubIndicatorX = x;
                line.style.top = y + 'px';
                line.style.width = width + 'px';
                if (!nav.hasAttribute('data-stream-indicator')) nav.setAttribute('data-stream-indicator','true');
            }
            function schedule() {
                if (!frame) frame = win.requestAnimationFrame(scan);
            }
            const observer = new win.MutationObserver(records => { if (records.some(r => !r.target.closest?.('.stream-sliding-indicator'))) schedule(); });
            observer.observe(doc.body, {childList: true, subtree: true,
                attributes: true, attributeFilter: ['data-stale', 'class', 'style', 'hidden', 'kind']});
            win.__streamhubCatalogFade = observer;
            scan();
        }
        const id = 'streamhub-voltar-topo';
        if (win.__streamhubTopoCleanup) win.__streamhubTopoCleanup();
        const btn = doc.createElement('button');
        btn.id = id;
        btn.type = 'button';
        btn.setAttribute('aria-label', 'Voltar ao topo');
        btn.title = 'Voltar ao topo';
        btn.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
        btn.style.cssText = 'position:fixed;right:28px;bottom:28px;width:48px;height:48px;border:0;border-radius:50%;background:#E50914;color:white;display:grid;place-items:center;z-index:999;cursor:pointer;box-shadow:0 4px 16px #0008;opacity:0;visibility:hidden;transform:translateY(12px);transition:opacity .25s,transform .25s,visibility .25s,background .2s;';
        doc.body.appendChild(btn);
        function scroller() {
            const main = doc.querySelector('[data-testid="stMain"]');
            const view = doc.querySelector('[data-testid="stAppViewContainer"]');
            return [main, view, doc.scrollingElement].find(el => el && el.scrollHeight > el.clientHeight + 2 && (el === doc.scrollingElement || /auto|scroll/.test(win.getComputedStyle(el).overflowY))) || doc.scrollingElement;
        }
        function update() {
            const el = scroller();
            const max = el.scrollHeight - el.clientHeight;
            const show = max > 0 && el.scrollTop / max >= 1/3;
            btn.style.opacity = show ? '1' : '0';
            btn.style.visibility = show ? 'visible' : 'hidden';
            btn.style.transform = show ? 'translateY(0)' : 'translateY(12px)';
            btn.tabIndex = show ? 0 : -1;
        }
        btn.onclick = () => scroller().scrollTo({top:0, behavior:win.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
        btn.onmouseenter = () => btn.style.background = '#B20710';
        btn.onmouseleave = () => btn.style.background = '#E50914';
        doc.addEventListener('scroll', update, true);
        win.addEventListener('resize', update);
        const observer = new win.ResizeObserver(update);
        const content = doc.querySelector('.block-container');
        if (content) observer.observe(content);
        const cleanup = () => {
            doc.removeEventListener('scroll', update, true);
            win.removeEventListener('resize', update);
            observer.disconnect();
            btn.remove();
            if (win.__streamhubTopoCleanup === cleanup) delete win.__streamhubTopoCleanup;
        };
        win.__streamhubTopoCleanup = cleanup;
        window.addEventListener('pagehide', cleanup, {once:true});
        const mutation = new win.MutationObserver(() => {
            if (!doc.querySelector('.st-key-nav_assinante') || !window.frameElement?.isConnected) {
                mutation.disconnect(); cleanup();
            }
        });
        mutation.observe(doc.body, {childList:true,subtree:true});
        window.addEventListener('pagehide', () => mutation.disconnect(), {once:true});
        update();
    })();
    </script>
    """, height=0, scrolling=False)
