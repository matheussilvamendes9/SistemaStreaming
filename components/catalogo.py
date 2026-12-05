import streamlit as st
import pandas as pd
from urllib.parse import urlencode

from api.api_client import fazer_requisicao, ErroAPI, consultar_catalogo, MODO_MOCK
import unicodedata
import re

from components.visual_streaming import (
    aplicar_estilo_streaming,
    mostrar_cartao
)

# FUNÇÕES AUXILIARES DE INTERFACE
# (as classes CSS são definidas no app.py)


def formatar_numero(valor):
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



# PÁGINA

def mostrar_catalogo_usuario(generos, conteudos, token):

    aplicar_estilo_streaming()

    st.markdown("""
    <style>
    .block-container {
        max-width: 100% !important;
        padding-left: 48px !important;
        padding-right: 48px !important;
        padding-top: 32px !important;
    }

    @media (max-width: 700px) {
        .block-container {
            padding-left: 16px !important;
            padding-right: 16px !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    # Cabeçalho do catálogo
    st.markdown("""
    <div class="stream-catalog-header">
        <div class="stream-catalog-label">
            STREAMHUB · CATÁLOGO
        </div>
        <div class="stream-catalog-title">
            Explore o catálogo
        </div>
        <div class="stream-catalog-description">
            Encontre sua próxima história.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Pesquisa e filtros
    col_busca, col_genero = st.columns([3, 1])

    with col_busca:
        busca = st.text_input(
            "Pesquisar por título",
            placeholder="Pesquisar filmes e séries...",
            label_visibility="collapsed",
            key="catalogo_busca"
        )

    with col_genero:
        genero_filtro = st.selectbox(
            "Gênero",
            ["Todos os gêneros"] + [g["nome"] for g in generos],
            label_visibility="collapsed",
            key="catalogo_genero"
        )

    tipo_filtro = st.radio(
        "Tipo de conteúdo",
        ["Todos", "Filmes", "Séries"],
        horizontal=True,
        label_visibility="collapsed",
        key="catalogo_tipo"
    )

    tipo_db = {
        "Todos": None,
        "Filmes": "filme",
        "Séries": "serie"
    }[tipo_filtro]

    # Filtra os conteúdos já carregados, sem novas requisições.
    def normalizar(texto):
        return "".join(c for c in unicodedata.normalize("NFKD", texto.casefold())
                       if not unicodedata.combining(c))

    def nomes_generos(conteudo):
        valores = conteudo.get("generos") or []
        if isinstance(valores, str):
            valores = re.split(r"\s*(?:·|,)\s*", valores)
        return {normalizar(g.strip()) for g in valores}

    filtrados = [c for c in conteudos
                 if (not busca.strip() or normalizar(busca.strip()) in normalizar(c["titulo"]))
                 and (not tipo_db or c["tipo"] == tipo_db)
                 and (genero_filtro == "Todos os gêneros"
                      or normalizar(genero_filtro) in nomes_generos(c))]

    # Quantidade de resultados
    quantidade = len(filtrados)

    st.caption(
        f"{quantidade} "
        f"{'conteúdo encontrado' if quantidade == 1 else 'conteúdos encontrados'}"
    )

    if not filtrados:
        st.info("Nenhum conteúdo encontrado com esses filtros.")
        return

    # Grade de cartões
    quantidade_colunas = 6

    for inicio in range(0, quantidade, quantidade_colunas):

        fileira = filtrados[
            inicio:inicio + quantidade_colunas
        ]

        colunas = st.columns(
            quantidade_colunas,
            gap="medium"
        )

        for coluna, conteudo in zip(colunas, fileira):
            with coluna:
                mostrar_cartao(conteudo)

        st.write("")


def mostrar_catalogo(papel="admin"):

    token = st.session_state.get("token")

    if papel != "admin":
        try:
            generos = consultar_catalogo("/generos", token, MODO_MOCK)
            conteudos = consultar_catalogo("/conteudos", token, MODO_MOCK)
        except ErroAPI as e:
            st.error(f"Erro ao carregar o catálogo: {e}")
            return
        mostrar_catalogo_usuario(generos, conteudos, token)
        return

    try:
        generos = fazer_requisicao(
            "GET",
            "/generos",
            token=token
        )

        conteudos = fazer_requisicao(
            "GET",
            "/conteudos",
            token=token
        )

    except ErroAPI as e:
        st.error(f"Erro ao carregar o catálogo: {e}")
        return


    cabecalho_pagina(
        "GESTÃO",
        "Catálogo",
        "Cadastre, consulte, edite e exclua filmes, séries e episódios."
    )

    
    # Indicadores
    
    total = len(conteudos)
    filmes = sum(c["tipo"] == "filme" for c in conteudos)
    series = sum(c["tipo"] == "serie" for c in conteudos)
    episodios_total = sum(c.get("total_episodios", 0) for c in conteudos)

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        cartao_indicador(
            "🎬", "Conteúdos",
            formatar_numero(total),
            "Filmes e séries no catálogo"
        )

    with col2:
        cartao_indicador(
            "🍿", "Filmes",
            formatar_numero(filmes),
            "Títulos do tipo filme"
        )

    with col3:
        cartao_indicador(
            "📺", "Séries",
            formatar_numero(series),
            "Títulos do tipo série"
        )

    with col4:
        cartao_indicador(
            "🎞️", "Episódios",
            formatar_numero(episodios_total),
            "Episódios cadastrados"
        )

    st.write("")
    st.write("")

    
    # Dados auxiliares
    
    nomes_generos = [g["nome"] for g in generos]
    mapa_generos = {g["nome"]: g["id_genero"] for g in generos}

    opcoes = {
        f'{c["titulo"]} (ID: {c["id_conteudo"]})': c["id_conteudo"]
        for c in conteudos
    }

    
    # Seções principais
    
    aba_conteudos, aba_episodios = st.tabs([
        "Conteúdos",
        "Episódios"
    ])

    # ========================================================
    # CONTEÚDOS
    # ========================================================
    with aba_conteudos:

        titulo_secao(
            "Conteúdos cadastrados",
            "Pesquise por título ou filtre por tipo."
        )

        with st.container(border=True):

            col_busca, col_filtro = st.columns([3, 1], gap="medium")

            with col_busca:
                busca = st.text_input(
                    "Pesquisar por título",
                    placeholder="🔍  Digite o nome do conteúdo..."
                )

            with col_filtro:
                tipo_filtro = st.selectbox(
                    "Filtrar por tipo",
                    ["Todos", "Filme", "Série"]
                )

            tipo_db = {
                "Todos": None,
                "Filme": "filme",
                "Série": "serie"
            }[tipo_filtro]

            parametros = {}

            if busca.strip():
                parametros["busca"] = busca.strip()

            if tipo_db:
                parametros["tipo"] = tipo_db

            endpoint = "/conteudos"

            if parametros:
                endpoint += f"?{urlencode(parametros)}"

            try:
                filtrados = fazer_requisicao(
                    "GET",
                    endpoint,
                    token=token
                )

            except ErroAPI as e:
                st.error(f"Erro ao consultar conteúdos: {e}")
                return

            if filtrados:
                df = pd.DataFrame(filtrados)

                df = df.rename(columns={
                    "id_conteudo": "ID",
                    "titulo": "Título",
                    "tipo": "Tipo",
                    "ano_lancamento": "Ano",
                    "duracao_minutos": "Duração (min)",
                    "generos": "Gêneros",
                    "total_episodios": "Episódios"
                })

                df["Tipo"] = df["Tipo"].map({
                    "filme": "🍿 Filme",
                    "serie": "📺 Série"
                })

                st.caption(
                    f"{formatar_numero(len(df))} "
                    f"{'resultado' if len(df) == 1 else 'resultados'}"
                )

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("Nenhum conteúdo encontrado.")

        st.write("")

        titulo_secao(
            "Ações",
            "Cadastre, edite ou exclua filmes e séries."
        )

        aba_cad, aba_edit, aba_exc = st.tabs([
            "Cadastrar",
            "Editar",
            "Excluir"
        ])

        
        # Cadastro de conteúdo
        
        with aba_cad:

            with st.container(border=True):

                st.markdown("**Cadastrar conteúdo**")

                with st.form(
                    "form_cadastro_conteudo",
                    clear_on_submit=True,
                    border=False
                ):

                    titulo = st.text_input("Título")

                    col_tipo, col_ano = st.columns(2, gap="medium")

                    with col_tipo:
                        tipo = st.selectbox(
                            "Tipo de conteúdo",
                            ["Filme", "Série"],
                            key="cadastro_tipo"
                        )

                    with col_ano:
                        ano = st.number_input(
                            "Ano de lançamento",
                            min_value=1888,
                            max_value=2100,
                            value=2020,
                            step=1,
                            key="cadastro_ano"
                        )

                    duracao = st.number_input(
                        "Duração em minutos (obrigatória para filmes)",
                        min_value=0,
                        max_value=10000,
                        value=0,
                        step=1,
                        help="Para séries, deixe 0. A duração será informada nos episódios."
                    )

                    generos_selecionados = st.multiselect(
                        "Gêneros",
                        options=nomes_generos
                    )

                    cadastrar = st.form_submit_button(
                        "Cadastrar conteúdo",
                        use_container_width=True,
                        type="primary"
                    )

                    if cadastrar:

                        if not titulo.strip():
                            st.error("Informe o título do conteúdo.")

                        elif tipo == "Filme" and duracao <= 0:
                            st.error("Informe a duração do filme.")

                        elif not generos:
                            st.error("Não existem gêneros cadastrados no banco.")

                        else:
                            try:
                                ids = [
                                    mapa_generos[nome]
                                    for nome in generos_selecionados
                                ]

                                fazer_requisicao(
                                    "POST",
                                    "/conteudos",
                                    token=token,
                                    dados={
                                        "titulo": titulo.strip(),
                                        "tipo": "filme" if tipo == "Filme" else "serie",
                                        "ano_lancamento": int(ano),
                                        "duracao_minutos": int(duracao) if duracao > 0 else None,
                                        "ids_generos": ids
                                    }
                                )

                                st.success("Conteúdo cadastrado com sucesso!")
                                consultar_catalogo.clear()
                                st.rerun()

                            except Exception as e:
                                st.error(f"Erro ao cadastrar conteúdo: {e}")

        
        # Edição de conteúdo
        
        with aba_edit:

            if conteudos:

                with st.container(border=True):

                    st.markdown("**Editar conteúdo**")

                    selecionado = st.selectbox(
                        "Selecione o conteúdo",
                        list(opcoes.keys()),
                        key="conteudo_editar"
                    )

                    id_editar = opcoes[selecionado]

                    try:
                        conteudo = fazer_requisicao(
                            "GET",
                            f"/conteudos/{id_editar}",
                            token=token
                        )

                    except ErroAPI as e:
                        st.error(f"Erro ao carregar conteúdo: {e}")
                        return

                    tipo_atual = conteudo["tipo"]
                    duracao_atual = conteudo["duracao_minutos"] or 0

                    generos_atuais = [
                        g["nome"]
                        for g in generos
                        if g["id_genero"] in conteudo["ids_generos"]
                    ]

                    with st.form("form_edicao_conteudo", border=False):

                        novo_titulo = st.text_input(
                            "Título",
                            value=conteudo["titulo"]
                        )

                        col_tipo, col_ano = st.columns(2, gap="medium")

                        with col_tipo:
                            novo_tipo = st.selectbox(
                                "Tipo",
                                ["Filme", "Série"],
                                index=0 if tipo_atual == "filme" else 1
                            )

                        with col_ano:
                            novo_ano = st.number_input(
                                "Ano de lançamento",
                                min_value=1888,
                                max_value=2100,
                                value=int(conteudo["ano_lancamento"]),
                                step=1
                            )

                        nova_duracao = st.number_input(
                            "Duração em minutos (obrigatória para filmes)",
                            min_value=0,
                            max_value=10000,
                            value=int(duracao_atual),
                            step=1
                        )

                        novos_generos = st.multiselect(
                            "Gêneros",
                            options=nomes_generos,
                            default=generos_atuais
                        )

                        salvar = st.form_submit_button(
                            "Salvar alterações",
                            use_container_width=True,
                            type="primary"
                        )

                        if salvar:

                            if not novo_titulo.strip():
                                st.error("Informe o título do conteúdo.")

                            elif novo_tipo == "Filme" and nova_duracao <= 0:
                                st.error("Informe a duração do filme.")

                            else:
                                try:
                                    ids = [
                                        mapa_generos[nome]
                                        for nome in novos_generos
                                    ]

                                    fazer_requisicao(
                                        "PUT",
                                        f"/conteudos/{id_editar}",
                                        token=token,
                                        dados={
                                            "titulo": novo_titulo.strip(),
                                            "tipo": "filme" if novo_tipo == "Filme" else "serie",
                                            "ano_lancamento": int(novo_ano),
                                            "duracao_minutos": int(nova_duracao) if nova_duracao > 0 else None,
                                            "ids_generos": ids
                                        }
                                    )

                                    st.success("Conteúdo atualizado com sucesso!")
                                    consultar_catalogo.clear()
                                    st.rerun()

                                except Exception as e:
                                    st.error(f"Erro ao atualizar conteúdo: {e}")

            else:
                st.info("Não existem conteúdos para editar.")

        
        # Exclusão de conteúdo
        
        with aba_exc:

            if conteudos:

                with st.container(border=True):

                    st.markdown("**Excluir conteúdo**")

                    st.warning(
                        "Esta ação não pode ser desfeita.",
                        icon="⚠️"
                    )

                    conteudo_excluir = st.selectbox(
                        "Selecione o conteúdo que deseja excluir",
                        list(opcoes.keys()),
                        key="conteudo_excluir"
                    )

                    id_excluir = opcoes[conteudo_excluir]

                    confirmar = st.checkbox(
                        "Confirmo que desejo excluir este conteúdo.",
                        key="confirmar_exclusao_conteudo"
                    )

                    if st.button(
                        "Excluir conteúdo",
                        use_container_width=True,
                        type="primary"
                    ):

                        if confirmar:
                            try:
                                fazer_requisicao(
                                    "DELETE",
                                    f"/conteudos/{id_excluir}",
                                    token=token
                                )

                                st.success("Conteúdo excluído com sucesso!")
                                consultar_catalogo.clear()
                                st.rerun()

                            except Exception as e:
                                st.error(f"Erro ao excluir conteúdo: {e}")

                        else:
                            st.warning("Confirme a exclusão antes de continuar.")

            else:
                st.info("Não existem conteúdos para excluir.")

    # ========================================================
    # EPISÓDIOS
    # ========================================================
    with aba_episodios:

        series_cadastradas = [
            c for c in conteudos if c["tipo"] == "serie"
        ]

        if not series_cadastradas:

            st.info(
                "Cadastre uma série no catálogo antes de gerenciar episódios."
            )

        else:

            opcoes_series = {
                f'{s["titulo"]} (ID: {s["id_conteudo"]})': s["id_conteudo"]
                for s in series_cadastradas
            }

            titulo_secao(
                "Episódios da série",
                "Selecione uma série para consultar e gerenciar seus episódios."
            )

            with st.container(border=True):

                serie_selecionada = st.selectbox(
                    "Selecione a série",
                    list(opcoes_series.keys()),
                    key="serie_episodios"
                )

                id_serie = opcoes_series[serie_selecionada]

                try:
                    episodios = fazer_requisicao(
                        "GET",
                        f"/conteudos/{id_serie}/episodios",
                        token=token
                    )

                except ErroAPI as e:
                    st.error(f"Erro ao carregar episódios: {e}")
                    return

                if episodios:

                    df_ep = pd.DataFrame(episodios)

                    df_ep = df_ep.rename(columns={
                        "id_episodio": "ID",
                        "titulo": "Título",
                        "temporada": "Temporada",
                        "episodio": "Episódio",
                        "duracao_minutos": "Duração (min)"
                    })

                    colunas = [
                        "ID", "Título", "Temporada",
                        "Episódio", "Duração (min)"
                    ]

                    st.caption(
                        f"{formatar_numero(len(df_ep))} "
                        f"{'episódio' if len(df_ep) == 1 else 'episódios'}"
                    )

                    st.dataframe(
                        df_ep[colunas],
                        use_container_width=True,
                        hide_index=True
                    )

                else:
                    st.info("Esta série ainda não possui episódios.")

            st.write("")

            opcoes_episodios = {
                f'T{ep["temporada"]}E{ep["episodio"]} - {ep["titulo"]} (ID: {ep["id_episodio"]})':
                ep["id_episodio"]
                for ep in episodios
            }

            titulo_secao(
                "Ações",
                "Cadastre, edite ou exclua episódios da série selecionada."
            )

            aba_cad_ep, aba_edit_ep, aba_exc_ep = st.tabs([
                "Cadastrar",
                "Editar",
                "Excluir"
            ])

            # 
            # Cadastro de episódio
            # 
            with aba_cad_ep:

                with st.container(border=True):

                    st.markdown("**Cadastrar episódio**")

                    with st.form(
                        "form_cadastro_episodio",
                        clear_on_submit=True,
                        border=False
                    ):

                        titulo_ep = st.text_input("Título do episódio")

                        col_temp, col_num, col_dur = st.columns(3, gap="medium")

                        with col_temp:
                            temporada = st.number_input(
                                "Temporada",
                                min_value=1,
                                value=1,
                                step=1
                            )

                        with col_num:
                            numero = st.number_input(
                                "Número do episódio",
                                min_value=1,
                                value=1,
                                step=1
                            )

                        with col_dur:
                            duracao_ep = st.number_input(
                                "Duração em minutos",
                                min_value=1,
                                value=40,
                                step=1
                            )

                        cadastrar_ep = st.form_submit_button(
                            "Cadastrar episódio",
                            use_container_width=True,
                            type="primary"
                        )

                        if cadastrar_ep:

                            if not titulo_ep.strip():
                                st.error("Informe o título do episódio.")

                            else:
                                try:
                                    fazer_requisicao(
                                        "POST",
                                        f"/conteudos/{id_serie}/episodios",
                                        token=token,
                                        dados={
                                            "titulo": titulo_ep.strip(),
                                            "temporada": int(temporada),
                                            "episodio": int(numero),
                                            "duracao_minutos": int(duracao_ep)
                                        }
                                    )

                                    st.success("Episódio cadastrado com sucesso!")
                                    consultar_catalogo.clear()
                                    st.rerun()

                                except Exception as e:
                                    st.error(f"Erro ao cadastrar episódio: {e}")

            # 
            # Edição de episódio
            # 
            with aba_edit_ep:

                if not episodios:
                    st.info("Esta série ainda não possui episódios.")

                else:
                    with st.container(border=True):

                        st.markdown("**Editar episódio**")

                        rotulo_edicao = st.selectbox(
                            "Episódio",
                            list(opcoes_episodios.keys()),
                            key=f"sel_editar_ep_{id_serie}"
                        )
                        id_ep_edicao = opcoes_episodios[rotulo_edicao]
                        ep_atual = next(
                            e for e in episodios
                            if e["id_episodio"] == id_ep_edicao
                        )

                        with st.form(
                            f"form_edicao_episodio_{id_ep_edicao}",
                            border=False
                        ):

                            novo_titulo = st.text_input(
                                "Título do episódio",
                                value=ep_atual["titulo"]
                            )

                            c1, c2, c3 = st.columns(3, gap="medium")

                            with c1:
                                nova_temp = st.number_input(
                                    "Temporada", min_value=1, step=1,
                                    value=int(ep_atual["temporada"])
                                )
                            with c2:
                                novo_num = st.number_input(
                                    "Número do episódio", min_value=1,
                                    step=1, value=int(ep_atual["episodio"])
                                )
                            with c3:
                                nova_dur = st.number_input(
                                    "Duração em minutos", min_value=1,
                                    step=1,
                                    value=int(ep_atual["duracao_minutos"])
                                )

                            salvar_ep = st.form_submit_button(
                                "Salvar alterações",
                                use_container_width=True,
                                type="primary"
                            )

                            if salvar_ep:
                                if not novo_titulo.strip():
                                    st.error("Informe o título do episódio.")
                                else:
                                    try:
                                        fazer_requisicao(
                                            "PUT",
                                            f"/conteudos/{id_serie}"
                                            f"/episodios/{id_ep_edicao}",
                                            token=token,
                                            dados={
                                                "titulo": novo_titulo.strip(),
                                                "temporada": int(nova_temp),
                                                "episodio": int(novo_num),
                                                "duracao_minutos": int(nova_dur)
                                            }
                                        )
                                        st.success("Episódio atualizado com sucesso!")
                                        consultar_catalogo.clear()
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"Erro ao atualizar episódio: {e}")

            # 
            # Exclusão de episódio
            # 
            with aba_exc_ep:

                if not episodios:
                    st.info("Esta série ainda não possui episódios.")

                else:
                    with st.container(border=True):

                        st.markdown("**Excluir episódio**")

                        rotulo_exclusao = st.selectbox(
                            "Episódio",
                            list(opcoes_episodios.keys()),
                            key=f"sel_excluir_ep_{id_serie}"
                        )
                        id_ep_exclusao = opcoes_episodios[rotulo_exclusao]

                        st.warning(
                            "Esta ação também apaga o histórico de "
                            "reproduções deste episódio e não pode ser desfeita."
                        )

                        confirmar = st.checkbox(
                            "Confirmo a exclusão deste episódio",
                            key=f"conf_excluir_ep_{id_ep_exclusao}"
                        )

                        if st.button(
                            "Excluir episódio",
                            type="primary",
                            use_container_width=True,
                            disabled=not confirmar,
                            key=f"btn_excluir_ep_{id_ep_exclusao}"
                        ):
                            try:
                                fazer_requisicao(
                                    "DELETE",
                                    f"/conteudos/{id_serie}"
                                    f"/episodios/{id_ep_exclusao}",
                                    token=token
                                )
                                st.success("Episódio excluído com sucesso!")
                                consultar_catalogo.clear()
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro ao excluir episódio: {e}")