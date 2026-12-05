
# Dados fictícios para desenvolvimento do catálogo.
# Este arquivo simula as operações que futuramente serão
# realizadas pela API FastAPI.

GENEROS = [
    {"id_genero": 1, "nome": "Ação"},
    {"id_genero": 2, "nome": "Aventura"},
    {"id_genero": 3, "nome": "Animação"},
    {"id_genero": 4, "nome": "Comédia"},
    {"id_genero": 5, "nome": "Drama"},
    {"id_genero": 6, "nome": "Fantasia"},
    {"id_genero": 7, "nome": "Ficção Científica"},
    {"id_genero": 8, "nome": "Romance"},
    {"id_genero": 9, "nome": "Suspense"},
    {"id_genero": 10, "nome": "Terror"},
    {"id_genero": 11, "nome": "Documentário"},
    {"id_genero": 12, "nome": "Musical"},
    {"id_genero": 13, "nome": "Esporte"},
]

CONTEUDOS = [
    {
        "id_conteudo": i,
        "titulo": titulo,
        "tipo": tipo,
        "ano_lancamento": ano,
        "duracao_minutos": duracao,
        "ids_generos": generos
    }
    for i, (titulo, tipo, ano, duracao, generos) in enumerate([
        ("Interestelar", "filme", 2014, 169, [5, 7]),
        ("Breaking Bad", "serie", 2008, None, [5, 9]),
        ("Oppenheimer", "filme", 2023, 180, [5]),
        ("A Origem", "filme", 2010, 148, [1, 7]),
        ("Batman", "filme", 2022, 176, [1, 9]),
        ("Duna: Parte Dois", "filme", 2024, 166, [2, 7]),
        ("Matrix", "filme", 1999, 136, [1, 7]),
        ("Clube da Luta", "filme", 1999, 139, [5, 9]),
        ("Whiplash", "filme", 2014, 107, [5]),
        ("Ilha do Medo", "filme", 2010, 138, [5, 9]),
        ("Dark", "serie", 2017, None, [7, 9]),
        ("Stranger Things", "serie", 2016, None, [7, 10]),
        ("Better Call Saul", "serie", 2015, None, [5]),
        ("The Last of Us", "serie", 2023, None, [5, 2]),
        ("Mr. Robot", "serie", 2015, None, [5, 9]),
        ("Game of Thrones", "serie", 2011, None, [5, 6]),
        ("F1: O Filme", "filme", 2025, 155, [1, 5, 13]),
        ("Avatar", "filme", 2009, 162, [1, 2, 7]),
    ], start=1)
]

EPISODIOS = [
    {
        "id_episodio": 1,
        "id_serie": 2,
        "titulo": "Piloto",
        "temporada": 1,
        "episodio": 1,
        "duracao_minutos": 58,
    },
    {
        "id_episodio": 2,
        "id_serie": 2,
        "titulo": "O Gato na Bolsa",
        "temporada": 1,
        "episodio": 2,
        "duracao_minutos": 48,
    },
]

# Amostra de episódios para testar a navegação por temporadas.
# Não representa o catálogo completo das séries.
for id_serie, temporada, numero, titulo, duracao in [
    (2, 1, 3, "...And the Bag's in the River", 48),
    (2, 2, 1, "Seven Thirty-Seven", 47),
    (2, 2, 2, "Grilled", 48),
    (11, 1, 1, "Segredos", 52),
    (11, 1, 2, "Mentiras", 45),
    (11, 2, 1, "Começos e finais", 54),
    (12, 1, 1, "O desaparecimento de Will Byers", 49),
    (12, 1, 2, "A estranha da Maple Street", 56),
    (13, 1, 1, "Uno", 53),
    (13, 1, 2, "Mijo", 46),
    (14, 1, 1, "When You're Lost in the Darkness", 81),
    (14, 1, 2, "Infected", 53),
    (15, 1, 1, "eps1.0_hellofriend.mov", 64),
    (15, 1, 2, "eps1.1_ones-and-zer0es.mpeg", 47),
    (16, 1, 1, "Winter Is Coming", 62),
    (16, 1, 2, "The Kingsroad", 56),
]:
    EPISODIOS.append({
        "id_episodio": len(EPISODIOS) + 1,
        "id_serie": id_serie,
        "titulo": titulo,
        "temporada": temporada,
        "episodio": numero,
        "duracao_minutos": duracao,
    })


# ----------------------------------------------------
# GÊNEROS
# ----------------------------------------------------

def listar_generos():
    return [genero.copy() for genero in GENEROS]


# ----------------------------------------------------
# CONTEÚDOS
# ----------------------------------------------------

def listar_catalogo(busca=None, tipo=None, id_genero=None):
    resultados = []

    for conteudo in CONTEUDOS:
        if busca and busca.lower() not in conteudo["titulo"].lower():
            continue

        if tipo and conteudo["tipo"] != tipo:
            continue

        if id_genero is not None and id_genero not in conteudo["ids_generos"]:
            continue

        item = conteudo.copy()

        item["generos"] = [
            genero["nome"]
            for genero in GENEROS
            if genero["id_genero"] in conteudo["ids_generos"]
        ]

        item["total_episodios"] = sum(
            episodio["id_serie"] == conteudo["id_conteudo"]
            for episodio in EPISODIOS
        )

        resultados.append(item)

    return resultados


def obter_conteudo(id_conteudo):
    for conteudo in CONTEUDOS:
        if conteudo["id_conteudo"] == id_conteudo:
            return conteudo.copy()

    raise ValueError("Conteúdo não encontrado.")


def criar_conteudo(
    titulo,
    tipo,
    ano_lancamento,
    duracao_minutos,
    ids_generos
):
    novo_id = max(
        [c["id_conteudo"] for c in CONTEUDOS],
        default=0
    ) + 1

    novo_conteudo = {
        "id_conteudo": novo_id,
        "titulo": titulo,
        "tipo": tipo,
        "ano_lancamento": ano_lancamento,
        "duracao_minutos": duracao_minutos,
        "ids_generos": list(ids_generos),
    }

    CONTEUDOS.append(novo_conteudo)


def atualizar_conteudo(
    id_conteudo,
    titulo,
    tipo,
    ano_lancamento,
    duracao_minutos,
    ids_generos
):
    for conteudo in CONTEUDOS:
        if conteudo["id_conteudo"] == id_conteudo:
            conteudo.update({
                "titulo": titulo,
                "tipo": tipo,
                "ano_lancamento": ano_lancamento,
                "duracao_minutos": duracao_minutos,
                "ids_generos": list(ids_generos),
            })
            return

    raise ValueError("Conteúdo não encontrado.")


def excluir_conteudo(id_conteudo):
    global CONTEUDOS, EPISODIOS

    if not any(
        c["id_conteudo"] == id_conteudo
        for c in CONTEUDOS
    ):
        raise ValueError("Conteúdo não encontrado.")

    CONTEUDOS = [
        c for c in CONTEUDOS
        if c["id_conteudo"] != id_conteudo
    ]

    EPISODIOS = [
        ep for ep in EPISODIOS
        if ep["id_serie"] != id_conteudo
    ]


# ----------------------------------------------------
# EPISÓDIOS
# ----------------------------------------------------

def listar_episodios(id_serie):
    return [
        ep.copy()
        for ep in EPISODIOS
        if ep["id_serie"] == id_serie
    ]


def obter_episodio(id_episodio):
    for episodio in EPISODIOS:
        if episodio["id_episodio"] == id_episodio:
            return episodio.copy()

    raise ValueError("Episódio não encontrado.")


def criar_episodio(
    id_serie,
    titulo,
    temporada,
    numero,
    duracao_minutos
):
    serie = obter_conteudo(id_serie)

    if serie["tipo"] != "serie":
        raise ValueError("Só é possível cadastrar episódios em séries.")

    novo_id = max(
        [ep["id_episodio"] for ep in EPISODIOS],
        default=0
    ) + 1

    EPISODIOS.append({
        "id_episodio": novo_id,
        "id_serie": id_serie,
        "titulo": titulo,
        "temporada": temporada,
        "episodio": numero,
        "duracao_minutos": duracao_minutos,
    })


def atualizar_episodio(
    id_episodio,
    titulo,
    temporada,
    numero,
    duracao_minutos
):
    for episodio in EPISODIOS:
        if episodio["id_episodio"] == id_episodio:
            episodio.update({
                "titulo": titulo,
                "temporada": temporada,
                "episodio": numero,
                "duracao_minutos": duracao_minutos,
            })
            return

    raise ValueError("Episódio não encontrado.")


def excluir_episodio(id_episodio):
    global EPISODIOS

    if not any(
        ep["id_episodio"] == id_episodio
        for ep in EPISODIOS
    ):
        raise ValueError("Episódio não encontrado.")

    EPISODIOS = [
        ep for ep in EPISODIOS
        if ep["id_episodio"] != id_episodio
    ]
