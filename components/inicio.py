import streamlit as st
from html import escape
import streamlit.components.v1 as components
from components.metadados import METADADOS

from api.api_client import fazer_requisicao, ErroAPI

from components.visual_streaming import (
    aplicar_estilo_streaming,
    obter_banner,
    imagem_base64,
    mostrar_fileira
)


def aplicar_estilo_inicio():
    st.markdown("""
    <style>

    /* Cabeçalho transparente sobre o banner */
    [data-testid="stHeader"] {
        background: transparent !important;
        border: none !important;
        position: fixed !important;
        top: 0;
        z-index: 1000;
    }

    .block-container {
        max-width: 100% !important;
        padding-top: 0 !important;
        padding-left: 24px !important;
        padding-right: 24px !important;
    }

    /* Na Home, a navegação fica sobre a imagem do destaque. */
    .st-key-nav_assinante,
    [data-testid="stVerticalBlockBorderWrapper"]:has(> .st-key-nav_assinante),
    [data-testid="stLayoutWrapper"]:has(> .st-key-nav_assinante) {
        background: transparent !important;
    }
    .st-key-nav_assinante {
        background: transparent !important;
    }

    .stream-hero {
        position: relative;
        box-sizing: border-box;
        min-height: 89vh;
        display: flex;
        align-items: flex-end;
        padding: 190px 48px 90px;
        border-radius: 0;
        background-size: cover;
        background-position: center;
        overflow: hidden;
        margin-top: -100px;
        margin-bottom: -100px;
        margin-left: -24px;
        margin-right: -24px;
    }

    .stream-hero-content {
        position: relative;
        max-width: 580px;
    }

    .stream-hero-label {
        color: #E50914;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 3px;
        margin-bottom: 12px;
    }

    .stream-hero-title {
        color: #FFFFFF;
        font-size: clamp(36px, 5vw, 64px);
        font-weight: 800;
        line-height: 1.1;
        margin-bottom: 16px;
    }

    .stream-hero-meta {
        color: #CCCCCC;
        font-size: 15px;
        font-weight: 500;
        margin-bottom: 16px;
    }

    .stream-hero-description {
        color: #E5E5E5;
        font-size: 17px;
        line-height: 1.6;
        max-width: 520px;
    }

    /* Responsividade */
    @media (max-width: 700px) {
        .stream-hero {
            padding: 24px;
            min-height: 420px;
            padding-top: 180px;
            margin-bottom: 0;
        }
    }

    /* Revelação dos cartões durante a rolagem */
    @keyframes stream-reveal {
        from {
            opacity: 0.15;
            transform: translateY(25px) scale(0.96);
        }

        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    @supports (animation-timeline: view()) {

        .stream-card {
            animation: stream-reveal linear both;
            animation-timeline: view();
            animation-range: entry 0% entry 70%;
        }

        .stream-section-title {
            animation: stream-reveal linear both;
            animation-timeline: view();
            animation-range: entry 0% entry 100%;
        }

    }

    /* Acessibilidade */
    @media (prefers-reduced-motion: reduce) {

        .stream-card,
        .stream-section-title {
            animation: none;
            opacity: 1;
            transform: none;
        }

    }

    .stream-section-title,
    .stream-card {
        position: relative;
        z-index: 2;
    }

    .stream-section-title{
        top: 12px;
    }


    .stream-hero-carousel { isolation: isolate; }
    .stream-hero-slide {
        position: absolute; inset: 0; opacity: 0; pointer-events: none;
        display: flex; align-items: flex-end; padding: inherit;
        background-size: cover; background-position: center;
        transition: opacity 800ms ease-in-out;
    }
    .stream-hero-slide.is-active { opacity: 1; z-index: 1; }
    .stream-hero-indicators {
        position: absolute; right: 48px; bottom: 115px; z-index: 3;
        display: flex; gap: 9px;
    }
    .stream-hero-indicators button {
        width: 30px; height: 24px; padding: 0; border: 0;
        background: transparent; cursor: pointer;
    }
    .stream-hero-indicators button::after {
        content: ""; display: block; height: 4px; border-radius: 4px;
        background: #888; transition: background 250ms;
    }
    .stream-hero-indicators button[aria-pressed="true"]::after { background: #E50914; }
    .stream-hero-indicators button:focus-visible { outline: 2px solid white; }
    @media (max-width: 700px) {
        .stream-hero-indicators { right: 24px; bottom: 8px; }
        .stream-hero-carousel { padding-bottom: 48px; }
    }
    @media (prefers-reduced-motion: reduce) {
        .stream-hero-slide { transition: none; }
    }
    </style>
    """, unsafe_allow_html=True)


def mostrar_destaque(destaques):
    slides = []
    indicadores = []
    for i, conteudo in enumerate(destaques):
        titulo = conteudo["titulo"]
        banner = obter_banner(titulo)
        generos = conteudo.get("generos", [])
        if isinstance(generos, list):
            generos = " · ".join(generos)
        meta = [str(conteudo.get("ano_lancamento", ""))]
        if generos:
            meta.append(generos)
        if conteudo.get("duracao_minutos"):
            h, m = divmod(int(conteudo["duracao_minutos"]), 60)
            meta.append(f"{h}h {m}min")
        descricao = METADADOS.get(titulo, {}).get("sinopse", "Explore este conteúdo disponível no StreamHub.")
        fundo = "linear-gradient(135deg, #252525, #141414)"
        if banner:
            imagem = imagem_base64(str(banner))
            fundo = (
                "linear-gradient(0deg, #141414 0%, rgba(20,20,20,0.85) 10%, rgba(20,20,20,0.3) 30%, transparent 60%), "
                "linear-gradient(90deg, rgba(0,0,0,0.95) 0%, rgba(0,0,0,0.65) 35%, rgba(0,0,0,0.05) 100%), "
                f"url('data:image/jpeg;base64,{imagem}')"
            )
        ativo = " is-active" if i == 0 else ""
        oculto = "false" if i == 0 else "true"
        slides.append(f'<div class="stream-hero-slide{ativo}" aria-hidden="{oculto}" style="background-image:{fundo}"><div class="stream-hero-content"><div class="stream-hero-label">STREAMHUB · EM DESTAQUE</div><div class="stream-hero-title">{escape(titulo)}</div><div class="stream-hero-meta">{escape(" · ".join(meta))}</div><div class="stream-hero-description">{escape(descricao)}</div></div></div>')
        indicadores.append(f'<button type="button" aria-label="Exibir {escape(titulo, quote=True)}" aria-pressed="{"true" if i == 0 else "false"}"></button>')
    controles = '<div class="stream-hero-indicators">' + ''.join(indicadores) + '</div>' if len(slides) > 1 else ''
    st.markdown('<div class="stream-hero stream-hero-carousel">' + ''.join(slides) + controles + '</div>', unsafe_allow_html=True)


def instalar_carrossel():
    components.html("""
    <script>
    (() => {
        const win = window.parent, doc = win.document;
        if (win.__streamHeroCleanup) win.__streamHeroCleanup();
        let hero, timer, observer, controller;
        const reduced = win.matchMedia('(prefers-reduced-motion: reduce)');
        function stop() { win.clearTimeout(timer); }
        function mount() {
            const next = doc.querySelector('.stream-hero-carousel');
            if (next === hero) return;
            stop(); controller?.abort(); hero = next;
            if (!hero) return;
            controller = new win.AbortController();
            const opts = {signal: controller.signal};
            const slides = [...hero.querySelectorAll('.stream-hero-slide')];
            const buttons = [...hero.querySelectorAll('.stream-hero-indicators button')];
            if (slides.length < 2) return;
            let index = 0, paused = false;
            function show(i) {
                index = i;
                slides.forEach((s,j) => {s.classList.toggle('is-active', j===i); s.setAttribute('aria-hidden', String(j!==i));});
                buttons.forEach((b,j) => b.setAttribute('aria-pressed', String(j===i)));
            }
            function schedule() {
                stop();
                if (!paused && !reduced.matches && !doc.hidden) timer = win.setTimeout(() => {show((index+1)%slides.length); schedule();}, 7000);
            }
            buttons.forEach((b,i) => b.addEventListener('click', () => {show(i); schedule();}, opts));
            function pauseState() { paused = hero.matches(':hover') || hero.contains(doc.activeElement); schedule(); }
            hero.addEventListener('mouseenter', pauseState, opts);
            hero.addEventListener('mouseleave', () => {paused = hero.contains(doc.activeElement); schedule();}, opts);
            hero.addEventListener('focusin', pauseState, opts);
            hero.addEventListener('focusout', e => {paused = hero.matches(':hover') || hero.contains(e.relatedTarget); schedule();}, opts);
            doc.addEventListener('visibilitychange', schedule, opts);
            show(0); schedule();
        }
        observer = new win.MutationObserver(mount);
        observer.observe(doc.body, {childList:true, subtree:true});
        mount();
        win.__streamHeroCleanup = () => {stop(); controller?.abort(); observer.disconnect();};
        window.addEventListener('pagehide', () => {stop(); controller?.abort(); observer.disconnect();}, {once:true});
    })();
    </script>
    """, height=0, width=0)


def mostrar_inicio(usuario):

    aplicar_estilo_streaming()
    aplicar_estilo_inicio()

    token = st.session_state.get("token")

    try:
        conteudos = fazer_requisicao(
            metodo="GET",
            endpoint="/conteudos",
            token=token
        )

    except ErroAPI as erro:
        st.error(f"Erro ao carregar conteúdos: {erro}")
        return

    if not conteudos:
        st.info("Ainda não existem conteúdos disponíveis.")
        return

    titulos = ["Interestelar", "F1: O Filme", "Avatar"]
    por_titulo = {c["titulo"].casefold(): c for c in conteudos if c["tipo"] == "filme"}
    destaques = [por_titulo[t.casefold()] for t in titulos if t.casefold() in por_titulo]
    mostrar_destaque(destaques or [conteudos[0]])

    filmes = [
        c for c in conteudos
        if c["tipo"] == "filme"
    ]

    series = [
        c for c in conteudos
        if c["tipo"] == "serie"
    ]

    recentes = sorted(
        conteudos,
        key=lambda c: c.get("ano_lancamento") or 0,
        reverse=True
    )

    mostrar_fileira(
        "Filmes em destaque",
        filmes,
        quantidade=6
    )

    mostrar_fileira(
        "Séries para explorar",
        series,
        quantidade=6
    )

    mostrar_fileira(
        "Lançamentos mais recentes",
        recentes,
        quantidade=6
    )

    instalar_carrossel()
