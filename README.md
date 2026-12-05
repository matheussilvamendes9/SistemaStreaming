# StreamHub — Sistema de Gerenciamento de Streaming

O **StreamHub** é um sistema acadêmico de gerenciamento de uma plataforma de streaming, desenvolvido em Python com Streamlit, FastAPI e MySQL.

A aplicação possui uma área administrativa, destinada ao gerenciamento de usuários, conteúdos, assinaturas e histórico de reprodução, e uma área do assinante, que apresenta uma interface inspirada em plataformas de streaming, com banners, carrosséis, pôsteres e informações sobre filmes, séries e episódios.

O projeto também contempla um módulo de análise de dados baseado em informações públicas do IMDb.

O sistema utiliza dois bancos de dados principais com finalidades distintas: um banco operacional, responsável pelas informações do StreamHub, e um banco analítico, destinado à exploração de dados do mercado audiovisual.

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

### Banco analítico — IMDb

O módulo de análise utiliza dados públicos disponibilizados pelo IMDb para apresentar informações sobre produções audiovisuais.

Entre as análises previstas no módulo estão:

- Indicadores gerais dos dados importados.
- Comparação entre tipos de produção.
- Distribuição das notas dos títulos.
- Evolução da quantidade de produções ao longo dos anos.
- Análise da duração média das produções.
- Ranking de filmes por gênero, considerando um mínimo de votos.

A integração do módulo analítico com a versão atual do sistema deve ser validada separadamente.

## Regras de negócio

O sistema implementa regras para garantir a consistência das informações armazenadas no banco operacional:

- Cada assinante deve selecionar um plano durante o cadastro.
- O cadastro do assinante e a criação de sua assinatura inicial são realizados em uma única transação.
- Cada usuário pode possuir, no máximo, uma assinatura ativa.
- A troca de plano encerra a assinatura anterior e cria uma nova assinatura, preservando o histórico.
- O valor registrado em uma assinatura representa o valor contratado naquele momento.
- Filmes possuem duração própria, enquanto séries possuem episódios com durações individuais.
- Uma série não pode possuir episódios duplicados na mesma temporada e posição.
- Reproduções consecutivas do mesmo filme ou episódio, realizadas pelo mesmo usuário, atualizam o registro anterior.
- A reprodução de um conteúdo ou episódio diferente gera um novo registro no histórico.
- Os horários de reprodução possuem precisão de microssegundos, utilizando DATETIME(6).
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
| Requests | Comunicação entre frontend e backend |
| Pandas | Manipulação de dados |
| Altair | Visualização de dados |
| python-dotenv | Gerenciamento de variáveis de ambiente |
| Pytest | Testes automatizados |
| GitHub Actions | Integração contínua |
| IMDb Datasets | Fonte dos dados analíticos |

## Arquitetura da aplicação

O StreamHub utiliza uma arquitetura em camadas, separando a interface, a comunicação HTTP, as regras de negócio e o acesso ao banco de dados.

```text
┌──────────────────────────────┐
│          Usuário             │
│ Administrador ou Assinante   │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│          Frontend            │
│          Streamlit           │
└──────────────┬───────────────┘
               │ HTTP / REST
               │ JWT
               ▼
┌──────────────────────────────┐
│           Backend            │
│           FastAPI            │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│          Serviços            │
│      Regras de negócio       │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│       Camada de conexão      │
│    mysql-connector-python    │
└──────────────┬───────────────┘
               │ SQL
               ▼
┌──────────────────────────────┐
│            MySQL             │
│         streaming_db         │
└──────────────────────────────┘
```

O fluxo operacional ocorre da seguinte maneira:

1. O usuário interage com a interface Streamlit.
2. O frontend envia requisições HTTP para a API FastAPI.
3. A API valida os dados, a autenticação e as permissões do usuário.
4. Os serviços executam as regras de negócio.
5. A camada de conexão realiza as operações no MySQL.
6. A API retorna os resultados ao frontend.
7. A interface apresenta as informações ao usuário.

A comunicação entre o frontend e o backend ocorre por meio de uma API REST, evitando o acesso direto do frontend operacional ao banco de dados.

## Organização do projeto

```text
SistemaStreaming/
│
├── .github/
│   └── workflows/
│
├── api/
│   ├── routers/
│   │   ├── auth.py
│   │   ├── usuarios.py
│   │   ├── catalogo.py
│   │   ├── assinaturas.py
│   │   ├── historico.py
│   │   ├── indicadores.py
│   │   └── planos.py
│   ├── api_client.py
│   ├── config.py
│   ├── dependencies.py
│   ├── errors.py
│   ├── main.py
│   ├── schemas.py
│   └── security.py
│
├── assets/
│   ├── banners/
│   └── posters/
│
├── components/
│   ├── login.py
│   ├── inicio.py
│   ├── usuarios.py
│   ├── catalogo.py
│   ├── assinaturas.py
│   ├── historico.py
│   ├── metadados.py
│   └── visual_streaming.py
│
├── database/
│   ├── connection.py
│   ├── criar_tabelas.sql
│   ├── criar_tabelas_testes.sql
│   ├── popular_catalogo.sql
│   ├── data_base_B.py
│   └── erros.py
│
├── mocks/
│   └── catalogo_mock.py
│
├── scripts/
│   ├── criar_admin.py
│   └── migrar_usuario.py
│
├── services/
│   ├── auth_service.py
│   ├── acesso_service.py
│   ├── usuario_service.py
│   ├── catalogo_service.py
│   ├── assinatura_service.py
│   ├── historico_service.py
│   └── ...
│
├── tests/
│   ├── integration/
│   ├── unit/
│   ├── test_auth.py
│   └── test_rotas_auth.py
│
├── .env
├── .gitignore
├── app.py
├── pytest.ini
├── requirements.txt
└── README.md
```

Alguns arquivos e diretórios auxiliares foram omitidos para simplificar a visualização. O arquivo `.env` deve ser criado localmente e não é versionado no Git.

## Como executar o projeto

### 1. Pré-requisitos

Antes de iniciar, é necessário ter instalado:

- Python 3.10 ou superior.
- MySQL Server, preferencialmente MySQL 8.4.
- Git.
- MySQL Workbench (opcional).

Certifique-se de que o serviço do MySQL esteja em execução antes de iniciar a aplicação.

### 2. Clonar o repositório

Abra um terminal e execute:

```bash
git clone -b integracao https://github.com/matheussilvamendes9/SistemaStreaming.git
```

Entre na pasta do projeto:

```bash
cd SistemaStreaming
```

Caso já possua o repositório clonado, atualize a branch de integração:

```bash
git switch integracao
git pull --ff-only origin integracao
```

Antes de trocar de branch, certifique-se de que não possui alterações locais que precisem ser preservadas.

### 3. Criar um ambiente virtual

Recomenda-se utilizar um ambiente virtual para instalar as dependências isoladamente.

No Windows:

```powershell
python -m venv venv
```

Ative o ambiente utilizando o PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Caso utilize o Prompt de Comando:

```cmd
venv\Scripts\activate
```

No Linux ou macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Instalar as dependências

Com o ambiente virtual ativado, execute:

```bash
python -m pip install -r requirements.txt
```

Para verificar possíveis incompatibilidades entre as dependências:

```bash
python -m pip check
```

### 5. Configurar os bancos de dados

O projeto utiliza os seguintes bancos MySQL:

| Banco | Finalidade |
|---|---|
| streaming_db | Informações operacionais do StreamHub |
| analise_db | Dados analíticos do IMDb |
| streaming_test_db | Ambiente isolado para testes automatizados |

O banco `streaming_test_db` é necessário apenas para a execução dos testes de integração.

#### 5.1. Criar os bancos

Acesse o MySQL utilizando uma conta com permissões administrativas e execute:

```sql
CREATE DATABASE IF NOT EXISTS streaming_db
    CHARACTER SET utf8mb4;

CREATE DATABASE IF NOT EXISTS analise_db
    CHARACTER SET utf8mb4;

CREATE DATABASE IF NOT EXISTS streaming_test_db
    CHARACTER SET utf8mb4;
```

#### 5.2. Criar as tabelas do banco operacional

Execute o arquivo:

```text
database/criar_tabelas.sql
```

O script é responsável pela criação das tabelas, restrições de integridade, triggers e registros iniciais necessários ao funcionamento do sistema.

O arquivo pode ser executado pelo MySQL Workbench ou pelo cliente de linha de comando do MySQL.

Exemplo utilizando o cliente MySQL:

```sql
SOURCE C:/caminho/SistemaStreaming/database/criar_tabelas.sql;
```

Substitua o caminho pelo diretório em que o projeto foi clonado.

#### 5.3. Criar um usuário para a aplicação

Por segurança, recomenda-se utilizar uma conta específica para o StreamHub, em vez da conta root do MySQL.

```sql
CREATE USER IF NOT EXISTS 'streamhub_app'@'localhost'
IDENTIFIED BY 'substitua_por_uma_senha_segura';

GRANT SELECT, INSERT, UPDATE, DELETE
ON streaming_db.*
TO 'streamhub_app'@'localhost';

GRANT SELECT, INSERT, UPDATE, DELETE
ON streaming_test_db.*
TO 'streamhub_app'@'localhost';
```

As permissões do banco de testes são necessárias apenas para quem pretende executar os testes de integração.

A configuração de permissões do banco analítico deve considerar as operações exigidas pelo módulo de análise.

#### 5.4. Atualizar bancos já existentes

Caso o banco operacional tenha sido criado antes da integração atual, é necessário atualizar a precisão da coluna `data_hora` da tabela `historico_reproducao`.

Realize um backup do banco antes de executar alterações estruturais.

```sql
ALTER TABLE streaming_db.historico_reproducao
MODIFY COLUMN data_hora DATETIME(6)
NOT NULL DEFAULT CURRENT_TIMESTAMP(6);
```

Caso o banco de testes também já esteja configurado:

```sql
ALTER TABLE streaming_test_db.historico_reproducao
MODIFY COLUMN data_hora DATETIME(6)
NOT NULL DEFAULT CURRENT_TIMESTAMP(6);
```

Essa atualização preserva os registros existentes e permite que novos horários sejam armazenados com precisão de microssegundos.

Não é necessário recriar o banco operacional para aplicar essa alteração.

Instalações novas que utilizarem os scripts SQL atualizados já possuirão essa configuração.

### 6. Popular o catálogo inicial

O projeto disponibiliza um script opcional para inserir conteúdos de demonstração no banco operacional:

```text
database/popular_catalogo.sql
```

O script inclui:

- 11 filmes.
- 7 séries.
- 18 episódios.
- Associações entre conteúdos e gêneros.
- Um gênero adicional.

Os conteúdos inseridos possuem correspondência com os pôsteres, banners e metadados disponibilizados no frontend.

Para executar pelo cliente MySQL:

```sql
SOURCE C:/caminho/SistemaStreaming/database/popular_catalogo.sql;
```

**Importante:** execute esse script apenas em um banco recém-configurado, com os registros iniciais do script de criação das tabelas e sem conteúdos cadastrados.

O script utiliza identificadores fixos e não deve ser executado repetidamente em um banco já populado.

### 7. Configurar as variáveis de ambiente

Na raiz do projeto, crie um arquivo chamado `.env`.

Exemplo de configuração:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=streamhub_app
DB_PASSWORD=sua_senha_segura

DB_STREAMING_NAME=streaming_db
DB_ANALISE_NAME=analise_db

JWT_SECRET=substitua_por_uma_chave_secreta_segura
JWT_ALGORITHM=HS256
JWT_EXPIRA_MINUTOS=60

CORS_ORIGINS=http://localhost:8501

STREAMHUB_MOCK=0
```

Substitua a senha pela senha configurada para o usuário do MySQL.

A variável `JWT_SECRET` deve possuir pelo menos 32 caracteres. Uma chave aleatória pode ser gerada utilizando:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copie a chave gerada para o campo `JWT_SECRET` do arquivo `.env`.

| Variável | Finalidade |
|---|---|
| DB_HOST | Endereço do servidor MySQL |
| DB_PORT | Porta do MySQL |
| DB_USER | Usuário do banco de dados |
| DB_PASSWORD | Senha do banco de dados |
| DB_STREAMING_NAME | Nome do banco operacional |
| DB_ANALISE_NAME | Nome do banco analítico |
| JWT_SECRET | Chave utilizada na assinatura dos tokens |
| JWT_ALGORITHM | Algoritmo utilizado nos tokens JWT |
| JWT_EXPIRA_MINUTOS | Tempo de validade dos tokens |
| CORS_ORIGINS | Origens permitidas pela configuração CORS |
| STREAMHUB_MOCK | Ativação ou desativação do modo de demonstração |

**Importante:** não compartilhe o arquivo `.env`, senhas, chaves JWT ou tokens de autenticação. O arquivo `.env` está incluído no `.gitignore` e não deve ser enviado ao GitHub.

### 8. Executar o backend

Abra um terminal na raiz do projeto, com o ambiente virtual ativado, e execute:

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

O backend ficará disponível no endereço:

```text
http://127.0.0.1:8000
```

A documentação interativa da API, gerada automaticamente pelo FastAPI, estará disponível em:

```text
http://127.0.0.1:8000/docs
```

As rotas da API utilizam o prefixo:

```text
/api/v1
```

Mantenha esse terminal aberto enquanto estiver utilizando a aplicação.

### 9. Executar o frontend

Abra um segundo terminal na raiz do projeto e ative novamente o ambiente virtual.

No PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Execute:

```bash
python -m streamlit run app.py
```

A aplicação estará disponível no navegador, normalmente no endereço:

```text
http://localhost:8501
```

Caso o navegador não abra automaticamente, copie o endereço apresentado no terminal.

Para o funcionamento completo do sistema, o MySQL, o backend FastAPI e o frontend Streamlit devem permanecer em execução simultaneamente.

### 10. Acessar o sistema

O script de criação das tabelas disponibiliza contas iniciais para desenvolvimento e demonstração.

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@streamhub.com | admin123 |
| Assinante | usuario@streamhub.com | usuario123 |

Essas credenciais são destinadas exclusivamente ao ambiente acadêmico de desenvolvimento. Não devem ser utilizadas em ambientes públicos ou de produção.

Também é possível criar uma conta administrativa utilizando o script:

```bash
python -m scripts.criar_admin
```

O script solicita as informações necessárias para a criação ou atualização da conta administrativa.

## Modo de demonstração

O frontend possui um modo mock que permite demonstrar parte da interface do assinante sem a necessidade de executar o backend e o MySQL.

Para ativar esse modo, configure:

```env
STREAMHUB_MOCK=1
```

Execute o frontend normalmente:

```bash
python -m streamlit run app.py
```

Utilize a seguinte conta de demonstração:

| Campo | Valor |
|---|---|
| E-mail | teste@streamhub.com |
| Senha | teste123 |

O modo mock utiliza dados simulados e não contempla todas as funcionalidades administrativas e operacionais.

Para retornar ao funcionamento completo do sistema, configure:

```env
STREAMHUB_MOCK=0
```

Reinicie o frontend após alterar o modo de execução. Caso a variável também tenha sido definida diretamente no terminal, certifique-se de que seu valor corresponda ao modo desejado.

## Testes automatizados

O projeto utiliza Pytest para validar as regras de negócio, a integração com o banco de dados, a autenticação e a autorização.

Os testes estão organizados em três grupos:

- Testes unitários dos serviços.
- Testes de integração com o MySQL.
- Testes de autenticação e autorização da API.

### 1. Preparar o banco de testes

Certifique-se de que o banco `streaming_test_db` foi criado e execute:

```text
database/criar_tabelas_testes.sql
```

Exemplo:

```sql
SOURCE C:/caminho/SistemaStreaming/database/criar_tabelas_testes.sql;
```

O usuário configurado no `.env` deve possuir permissões de consulta, inserção, atualização e exclusão nesse banco.

**Atenção:** os testes de integração realizam operações de limpeza, inserção, atualização e exclusão de registros. Nunca utilize o banco operacional como banco de testes.

### 2. Configurar o terminal de testes

Abra um terminal separado, ative o ambiente virtual e configure a variável de ambiente para utilizar o banco de testes.

No PowerShell:

```powershell
$env:DB_STREAMING_NAME = "streaming_test_db"
```

No Prompt de Comando:

```cmd
set DB_STREAMING_NAME=streaming_test_db
```

No Linux ou macOS:

```bash
export DB_STREAMING_NAME=streaming_test_db
```

### 3. Executar todos os testes

```bash
python -m pytest tests -q
```

Para uma execução detalhada:

```bash
python -m pytest tests -v
```

### 4. Executar grupos específicos

Testes unitários:

```bash
python -m pytest tests/unit -v
```

Testes de integração:

```bash
python -m pytest tests/integration -v
```

Testes de autenticação e autorização:

```bash
python -m pytest tests/test_auth.py tests/test_rotas_auth.py -v
```

### 5. Resultados da validação

Na consolidação da integração entre frontend, backend e banco de dados, foram obtidos os seguintes resultados locais:

| Categoria | Testes aprovados |
|---|---:|
| Testes unitários dos serviços | 213 |
| Testes de integração | 91 |
| Testes de autenticação e autorização | 42 |
| **Total** | **346** |

```text
346 passed, 1 warning in 10.89s
```

Todos os testes locais foram aprovados. O aviso registrado está relacionado à depreciação do httpx no TestClient e não comprometeu os resultados.

O projeto também utiliza GitHub Actions para integração contínua. O workflow associado ao Pull Request de integração do frontend foi concluído com sucesso.

### 6. Restaurar o ambiente após os testes

Após finalizar os testes, remova a variável temporária para voltar a utilizar as configurações do arquivo `.env`.

No PowerShell:

```powershell
Remove-Item Env:DB_STREAMING_NAME -ErrorAction SilentlyContinue
```

No Prompt de Comando:

```cmd
set DB_STREAMING_NAME=
```

No Linux ou macOS:

```bash
unset DB_STREAMING_NAME
```

## Documentação da API

Com o backend em execução, acesse:

```text
http://127.0.0.1:8000/docs
```

A documentação permite consultar os endpoints disponíveis, seus parâmetros, formatos de requisição e respostas.

Os principais grupos de rotas são:

| Grupo | Finalidade |
|---|---|
| /auth | Autenticação e cadastro |
| /usuarios | Gerenciamento de usuários |
| /conteudos | Gerenciamento e consulta do catálogo |
| /generos | Consulta e gerenciamento de gêneros |
| /planos | Consulta e gerenciamento de planos |
| /assinaturas | Gerenciamento de assinaturas |
| /historico | Histórico de reprodução |
| /indicadores | Indicadores administrativos |

As rotas protegidas utilizam autenticação por token JWT no formato Bearer.

## Banco analítico — IMDb

Os dados analíticos são obtidos a partir dos conjuntos de dados públicos disponibilizados pelo IMDb:

https://datasets.imdbws.com/

O banco `analise_db` é independente do banco operacional `streaming_db`.

A importação dos dados analíticos deve ser realizada de acordo com os scripts e procedimentos específicos do módulo de análise de dados.

A configuração e a validação completa desse módulo não fazem parte do procedimento de integração operacional descrito neste documento.

## Observações

- O StreamHub possui finalidade acadêmica e não implementa a transmissão real de vídeos.
- O módulo de assinaturas gerencia registros e planos, sem integração com gateways de pagamento.
- Os dados do IMDb são utilizados para análises do mercado audiovisual e não representam o comportamento dos usuários do StreamHub.
- Os pôsteres e banners são armazenados localmente no diretório `assets`.
- Os metadados visuais complementares são definidos no frontend.
- Conteúdos cadastrados posteriormente podem não possuir pôsteres, banners ou sinopses personalizadas.
- O modo mock é destinado à demonstração da interface e não substitui o funcionamento completo do backend.
- O cache do catálogo possui duração de 30 segundos, reduzindo requisições repetidas à API.
- As credenciais iniciais são destinadas exclusivamente ao desenvolvimento.
- O arquivo `.env` deve permanecer fora do controle de versão.

## Status do projeto

A integração entre o frontend Streamlit, o backend FastAPI e o banco operacional MySQL foi concluída na branch `integracao`.

A versão integrada foi validada por meio de testes manuais das áreas administrativa e do assinante, testes automatizados locais e integração contínua com GitHub Actions.

O projeto permanece em desenvolvimento acadêmico.