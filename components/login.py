
import streamlit as st

from api.api_client import fazer_requisicao


def mostrar_login():
    if "redirecionar_login" not in st.session_state:
        st.session_state["redirecionar_login"] = False

    if st.session_state["redirecionar_login"]:
        st.session_state["tela_login"] = "Entrar"
        st.session_state["redirecionar_login"] = False
    # Limpa os campos após um cadastro bem-sucedido
    if "cadastro_versao" not in st.session_state:
        st.session_state["cadastro_versao"] = 0

    versao = st.session_state["cadastro_versao"]
    """
    Exibe as telas de login e cadastro do StreamHub.
    """

    st.title("StreamHub")
    st.caption("Sua plataforma de streaming.")

    st.divider()

    # Busca os planos disponíveis sem autenticação.
    try:
        planos = fazer_requisicao(
            metodo="GET",
            endpoint="/planos"
        )
    except Exception as erro:
        planos = []
        erro_planos = str(erro)
    else:
        erro_planos = None

    # Centraliza as telas.
    _, coluna, _ = st.columns([1, 2, 1])

    with coluna:

        if "tela_login" not in st.session_state:
            st.session_state["tela_login"] = "Entrar"

        tela = st.radio(
            "Acesso",
            ["Entrar", "Criar conta"],
            horizontal=True,
            key="tela_login",
            label_visibility="collapsed"
        )

        # ==================================================
        # LOGIN
        # ==================================================

        if tela == "Entrar":

            st.subheader("Acessar conta")

            if st.session_state.pop("cadastro_sucesso", False):
                st.success(
                    "Conta criada com sucesso! "
                    "Agora entre com seu e-mail e senha."
                )

            with st.form("form_login"):

                email = st.text_input(
                    "E-mail",
                    placeholder="Digite seu e-mail"
                )

                senha = st.text_input(
                    "Senha",
                    type="password",
                    placeholder="Digite sua senha"
                )

                entrar = st.form_submit_button(
                    "Entrar",
                    use_container_width=True
                )

            if entrar:

                if not email.strip() or not senha:
                    st.warning(
                        "Preencha o e-mail e a senha."
                    )

                else:
                    try:
                        resultado = fazer_requisicao(
                            metodo="POST",
                            endpoint="/auth/login",
                            dados={
                                "email": email,
                                "senha": senha
                            }
                        )

                        st.session_state["token"] = (
                            resultado["access_token"]
                        )

                        st.session_state["usuario"] = (
                            resultado["usuario"]
                        )

                        st.session_state["autenticado"] = True

                        st.rerun()

                    except Exception as erro:
                        st.error(str(erro))

        # ==================================================
        # CADASTRO
        # ==================================================

        else:

            st.subheader("Criar sua conta")

            st.write(
                "Preencha os dados abaixo para começar."
            )

            if erro_planos:
                st.error(
                    f"Não foi possível carregar os planos: "
                    f"{erro_planos}"
                )

            elif not planos:
                st.warning(
                    "Não existem planos disponíveis para cadastro."
                )

            else:

                opcoes_planos = {
                    (
                        f'{plano["nome"]} - '
                        f'R$ {float(plano["valor"]):.2f}'
                        .replace(".", ",")
                    ): plano["id_plano"]
                    for plano in planos
                }

                with st.form(f"form_cadastro_{versao}", clear_on_submit=False):

                    nome = st.text_input(
                        "Nome completo",
                        key=f"cad_nome_{versao}"
                    )

                    email_cadastro = st.text_input(
                        "E-mail",
                        key=f"cad_email_{versao}"
                    )

                    senha_cadastro = st.text_input(
                        "Senha",
                        type="password",
                        key=f"cad_senha_{versao}"
                    )

                    confirmar_senha = st.text_input(
                        "Confirmar senha",
                        type="password",
                        key=f"cad_confirmar_senha_{versao}"
                    )

                    plano_escolhido = st.selectbox(
                        "Escolha seu plano",
                        list(opcoes_planos.keys()),
                        key=f"cad_plano_{versao}"
                    )

                    cadastrar = st.form_submit_button(
                        "Criar conta",
                        use_container_width=True
                    )

                if cadastrar:

                    if not nome.strip() or not email_cadastro.strip():
                        st.warning(
                            "Preencha seu nome e e-mail."
                        )

                    elif not senha_cadastro:
                        st.warning("Informe uma senha.")

                    elif len(senha_cadastro) < 8:
                        st.warning(
                            "A senha deve ter pelo menos 8 caracteres."
                        )

                    elif senha_cadastro != confirmar_senha:
                        st.warning(
                            "As senhas informadas não coincidem."
                        )

                    else:
                        try:
                            fazer_requisicao(
                                metodo="POST",
                                endpoint="/auth/register",
                                dados={
                                    "nome": nome.strip(),
                                    "email": email_cadastro.strip(),
                                    "senha": senha_cadastro,
                                    "id_plano": opcoes_planos[plano_escolhido]
                                }
                            )

                            # Limpa os campos do cadastro
                            st.session_state["cadastro_versao"] += 1
                            st.session_state["cadastro_sucesso"] = True
                            st.session_state["redirecionar_login"] = True

                            st.rerun()

                        except Exception as erro:
                            st.error(
                                f"Não foi possível criar a conta: {erro}"
                            )
