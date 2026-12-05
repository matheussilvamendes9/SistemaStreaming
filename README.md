# StreamHub — Sistema de Gerenciamento de Streaming

O **StreamHub** é um sistema acadêmico de gerenciamento de uma plataforma de streaming, desenvolvido em Python com Streamlit, FastAPI e MySQL, e executado em containers Docker.

A aplicação possui uma área administrativa, destinada ao gerenciamento de usuários, conteúdos, assinaturas e histórico de reprodução, e uma área do assinante, que apresenta uma interface inspirada em plataformas de streaming, com banners, carrosséis, pôsteres e informações sobre filmes, séries e episódios.

## Funcionalidades

### Autenticação e autorização

- Cadastro de usuários com seleção obrigatória de um plano de assinatura.
- Login utilizando e-mail e senha.
- Armazenamento seguro de senhas por meio de hash bcrypt.
- Autenticação baseada em tokens JWT.
- Controle de acesso baseado nos perfis de administrador e assinante.
- Proteção das rotas da API.
- Restrição do acesso dos assinantes aos seus próprios dados.

### Área administrativa

- **Visão geral:** apresentação dos principais indicadores do sistema.
- **Usuários:** cadastro, consulta, edição e exclusão de usuários.
- **Catálogo:** gerenciamento de filmes, séries, gêneros e episódios.
- **Assinaturas:** gerenciamento de assinaturas, troca de planos e encerramento de assinaturas.
- **Histórico:** gerenciamento dos registros de reprodução.
- **Indicadores:** acompanhamento da quantidade de usuários, conteúdos, reproduções e assinaturas ativas.
- **Ranking:** visualização dos conteúdos mais reproduzidos.

### Área do assinante

- Página inicial com banners de conteúdos em destaque.
- Carrosséis de filmes e séries.
- Catálogo visual com pôsteres.
- Busca de conteúdos por título.
- Filtros por gênero e tipo de conteúdo.
- Visualização de informações sobre filmes e séries.
- Navegação entre temporadas e episódios.
- Visualização das informações do perfil.
- Encerramento da sessão.

## Regras de negócio

- Cada assinante deve selecionar um plano durante o cadastro.
- O cadastro do assinante e a criação de sua assinatura inicial são realizados em uma única transação.
- Cada usuário pode possuir, no máximo, uma assinatura ativa.
- A troca de plano encerra a assinatura anterior e cria uma nova assinatura, preservando o histórico.
- O valor registrado em uma assinatura representa o valor contratado naquele momento.
- Filmes possuem duração própria, enquanto séries possuem episódios com durações individuais.
- Uma série não pode possuir episódios duplicados na mesma temporada e posição.
- Reproduções consecutivas do mesmo filme ou episódio, realizadas pelo mesmo usuário, atualizam o registro anterior.
- A reprodução de um conteúdo ou episódio diferente gera um novo registro no histórico.
- A exclusão de registros respeita os relacionamentos e as restrições de integridade definidos no banco de dados.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal |
| Streamlit | Interface web |
| FastAPI | Desenvolvimento da API REST |
| Uvicorn | Servidor da API |
| MySQL | Armazenamento dos dados |
| mysql-connector-python | Conexão com o MySQL |
| Pydantic | Validação dos dados da API |
| bcrypt | Hash de senhas |
| JWT | Autenticação e controle de acesso |
| Pandas | Manipulação de dados |
| Altair | Visualização de dados |
| python-dotenv | Gerenciamento de variáveis de ambiente |
| Pytest | Testes automatizados |
| Docker e Docker Compose | Execução containerizada do projeto |

## Arquitetura da aplicação

O StreamHub utiliza uma arquitetura em camadas, executada em três containers Docker.

```text
┌──────────────────────────────┐
│          Usuário             │
│ Administrador ou Assinante   │
└──────────────┬───────────────┘
               │ navegador (porta 8501)
               ▼
┌──────────────────────────────┐
│   Container: frontend        │
│   Streamlit                  │
└──────────────┬───────────────┘
               │ HTTP / REST + JWT
               ▼
┌──────────────────────────────┐
│   Container: api             │
│   FastAPI + serviços         │
│   (regras de negócio)        │
└──────────────┬───────────────┘
               │ SQL
               ▼
┌──────────────────────────────┐
│   Container: db              │
│   MySQL 8.0 (streaming_db)   │
└──────────────────────────────┘
```

O fluxo operacional ocorre da seguinte maneira:

1. O usuário interage com a interface Streamlit.
2. O frontend envia requisições HTTP para a API FastAPI.
3. A API valida os dados, a autenticação e as permissões do usuário.
4. Os serviços executam as regras de negócio e acessam o MySQL.
5. A API retorna os resultados ao frontend, que apresenta as informações.

O frontend não acessa o banco de dados diretamente; toda a comunicação passa pela API.

## Organização do projeto

```text
SistemaStreaming/
│
├── api/                    # API FastAPI (rotas, schemas, segurança)
├── assets/                 # Pôsteres e banners
├── components/             # Telas do Streamlit
├── database/               # Conexão e scripts SQL
│   ├── connection.py
│   ├── criar_tabelas.sql
│   └── popular_catalogo.sql
├── docker/
│   └── db/
│       ├── Dockerfile      # Imagem do MySQL com os scripts de inicialização
│       └── 00_criar_bancos.sql
├── mocks/
├── scripts/
├── services/               # Regras de negócio
├── tests/
│
├── .dockerignore
├── .env                    # Não versionado
├── .env.exemplo
├── app.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

*Alguns arquivos e diretórios auxiliares foram omitidos para simplificar a visualização.*

## Como executar o projeto

O projeto é executado com Docker. Não é necessário instalar Python nem MySQL na máquina.

### 1. Pré-requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado e em execução (no Windows, com o backend WSL 2).
- Git.

Para conferir a instalação:

```bash
docker --version
docker compose version
```

### 2. Clonar o repositório

```bash
git clone -b integracao https://github.com/matheussilvamendes9/SistemaStreaming.git
cd SistemaStreaming
```

### 3. Configurar o arquivo `.env`

Copie o arquivo de exemplo e preencha os valores.

Linux ou macOS:

```bash
cp .env.exemplo .env
```

Windows (PowerShell):

```powershell
Copy-Item .env.exemplo .env
```

Conteúdo do `.env`:

```env
DB_PASSWORD=sua_senha_para_o_usuario_da_aplicacao
MYSQL_ROOT_PASSWORD=sua_senha_para_o_root
JWT_SECRET=chave_com_pelo_menos_32_caracteres
JWT_EXPIRA_MINUTOS=60
```

| Variável | Finalidade |
|---|---|
| `DB_PASSWORD` | Senha do usuário `streamhub_app`, utilizado pela aplicação |
| `MYSQL_ROOT_PASSWORD` | Senha do usuário `root` do MySQL do container (padrão: `root_dev`) |
| `JWT_SECRET` | Chave de assinatura dos tokens (mínimo de 32 caracteres) |
| `JWT_EXPIRA_MINUTOS` | Tempo de validade dos tokens |

O host do banco, o nome do banco, o usuário e o endereço da API são definidos pelo próprio `docker-compose.yml`. Para gerar o `JWT_SECRET`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Importante:** não compartilhe o arquivo `.env` nem o envie ao GitHub.

### 4. Subir os containers

Na raiz do projeto:

```bash
docker compose up --build
```

Na primeira execução, o Docker baixa as imagens, instala as dependências e inicializa o banco, o que pode levar alguns minutos. O MySQL executa automaticamente, nesta ordem:

1. `docker/db/00_criar_bancos.sql`: prepara os bancos e as permissões do usuário da aplicação.
2. `database/criar_tabelas.sql`: cria as tabelas, restrições, triggers, planos e contas iniciais.
3. `database/popular_catalogo.sql`: insere o catálogo de demonstração (11 filmes, 7 séries e 18 episódios).

A API só inicia depois que o banco estiver saudável, e o frontend só inicia depois da API.

Para executar em segundo plano:

```bash
docker compose up -d --build
```

### 5. Acessar o sistema

| Serviço | Endereço |
|---|---|
| Sistema (frontend) | http://localhost:8501 |
| API | http://localhost:8000 |
| Documentação da API | http://localhost:8000/docs |

O banco é criado com contas iniciais para desenvolvimento e demonstração:

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@streamhub.com | admin123 |
| Assinante | usuario@streamhub.com | usuario123 |

Essas credenciais são destinadas exclusivamente ao ambiente acadêmico de desenvolvimento. Não devem ser utilizadas em ambientes públicos ou de produção.

## Comandos úteis

| Comando | Função |
|---|---|
| `docker compose ps` | Lista os containers e o estado de cada um |
| `docker compose logs -f api` | Acompanha os logs da API (também `db` e `frontend`) |
| `docker compose stop` | Pausa os containers, mantendo os dados |
| `docker compose down` | Remove os containers, mantendo os dados do banco |
| `docker compose down -v` | Remove os containers **e apaga o banco de dados** |
| `docker compose up -d --build` | Reconstrói as imagens após alterar o código |

## Acessar o banco de dados

O MySQL do container fica disponível na porta **3307** do computador, para não conflitar com um MySQL instalado localmente na porta 3306.

Pelo MySQL Workbench, crie uma conexão com:

| Campo | Valor |
|---|---|
| Hostname | `127.0.0.1` |
| Port | `3307` |
| Username | `root` (senha `MYSQL_ROOT_PASSWORD`) ou `streamhub_app` (senha `DB_PASSWORD`) |

Pelo terminal:

```bash
docker exec -it streamhub_db mysql -uroot -p
```

Exemplo de consulta para conferir o catálogo:

```sql
USE streaming_db;
SELECT id_conteudo, titulo, tipo FROM conteudo;
```

## Solução de problemas

| Problema | Solução |
|---|---|
| Erro de porta em uso (8000, 8501 ou 3307) | Encerre o programa que ocupa a porta (por exemplo, um `streamlit` ou `uvicorn` iniciado manualmente) ou altere a porta externa no `docker-compose.yml`. |
| `docker` não é reconhecido no terminal | Abra um novo terminal após instalar o Docker Desktop. Se persistir, adicione a pasta `resources\bin` do Docker ao PATH. |
| Erro de conexão com o daemon do Docker | Abra o Docker Desktop e aguarde a mensagem "Engine running". |
| Access denied ao conectar no MySQL | Use `root` com `MYSQL_ROOT_PASSWORD` (padrão `root_dev`) ou `streamhub_app` com `DB_PASSWORD`. |
| A tela não mostra conteúdos ou imagens | Confira se o catálogo foi carregado (18 conteúdos na tabela `conteudo`) e atualize a página. Os pôsteres são associados pelo título do conteúdo. |
| O banco não foi populado | Os scripts SQL só rodam na primeira inicialização. Execute `docker compose down -v` e suba novamente. |

## Observações

- Os scripts SQL são executados **somente na primeira inicialização**, quando o volume do banco está vazio. Para recarregá-los após alterar um arquivo `.sql`, execute `docker compose down -v` e suba novamente.
- As senhas definidas no `.env` só são aplicadas quando o banco é criado. Se alterar `DB_PASSWORD` ou `MYSQL_ROOT_PASSWORD` depois, recrie o volume com `docker compose down -v`.
- Os dados do MySQL ficam no volume `mysql_data` e permanecem após `docker compose down`.
- Dentro da rede do Docker, o frontend acessa a API pelo endereço `http://api:8000/api/v1`, definido pela variável `API_URL`.
- O arquivo `.dockerignore` impede que `.env`, `venv`, `.git` e arquivos temporários sejam copiados para as imagens.
- O StreamHub possui finalidade acadêmica e não implementa a transmissão real de vídeos.
- O módulo de assinaturas gerencia registros e planos, sem integração com gateways de pagamento.
- Os pôsteres e banners são armazenados localmente no diretório `assets`.
- Conteúdos cadastrados posteriormente podem não possuir pôsteres, banners ou sinopses personalizadas.
- O cache do catálogo possui duração de 30 segundos, reduzindo requisições repetidas à API.