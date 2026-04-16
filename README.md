# Gestão de Frota API

API REST para gerenciamento de motoristas, veículos, movimentações, abastecimentos e manutenções.

## Stack

- Python 3.12+ / Django 5 / DRF
- PostgreSQL 16
- SimpleJWT (autenticação)
- S3 / LocalStack (upload de fotos)
- drf-spectacular (Swagger)
- Docker Compose

## Perfis

| Perfil | Permissões |
|---|---|
| **Admin** | Tudo: usuários, motoristas, veículos, movimentações, manutenções |
| **Gestor** | CRUD de motoristas, veículos, movimentações e manutenções |
| **Motorista** | Visualiza veículos, registra saída/retorno e abastecimento |

Motorista logado é identificado automaticamente pelo token (relação `User → Driver`).

## Como rodar

```bash
# 1. Suba PostgreSQL e LocalStack
docker compose up -d

# 2. Crie o virtualenv e instale dependências
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# 3. Copie o .env de exemplo e preencha
cp .env.example .env

# 4. Migre e popule com dados de teste
python manage.py migrate
python manage.py seed

# 5. Suba o servidor
python manage.py runserver
```

Swagger UI: http://localhost:8000/api/v1/docs/

## Credenciais de teste (após `seed`)

| Email | Senha | Perfil |
|---|---|---|
| admin@frota.com | admin123 | Admin |
| gestor@frota.com | gestor123 | Gestor |
| joao@frota.com | motorista123 | Motorista |
| maria@frota.com | motorista123 | Motorista |
| pedro@frota.com | motorista123 | Motorista |

## Endpoints principais

Todos sob o prefixo `/api/v1/`. Detalhes completos no Swagger.

| Recurso | Rotas |
|---|---|
| **Auth** | `POST /auth/login/`, `POST /auth/token/refresh/`, `POST /auth/users/` |
| **Drivers** | `GET/POST /drivers/`, `GET/PATCH/DELETE /drivers/{id}/` |
| **Vehicles** | `GET/POST /vehicles/`, `GET/PATCH/DELETE /vehicles/{id}/` |
| **Movements** | `GET/POST /movements/`, `GET/PATCH/DELETE /movements/{id}/`, `PATCH /movements/{id}/return/` |
| **Fuelings** | `GET/POST /fuelings/`, `GET /fuelings/{id}/` |
| **Maintenances** | `GET/POST /maintenances/`, `GET/PATCH /maintenances/{id}/` |

## Estrutura do projeto

```
gestao-frota/
  fleet_api/         # settings, urls
  core/              # BaseModel (UUID + timestamps), pagination, storage
  utils/             # validators (CPF, placa, foto)
  accounts/          # CustomUser, JWT, permissions
  drivers/           # CRUD motoristas
  vehicles/          # CRUD veículos
  operations/        # movimentações, abastecimentos, manutenções
  seed/              # management command com dados de teste
```

Cada app tem `models.py`, `serializers.py`, `views.py`, `urls.py`, `filters.py`, `exceptions.py` e `tests/`.

## Testes

```bash
python manage.py test
```

`manage.py` detecta o comando `test` e carrega `fleet_api/settings_test.py` (SQLite em memória) automaticamente.

## Convenções

- Sem comentários no código — nomes autoexplicativos
- Sem números mágicos — sempre constantes nomeadas
- Sem strings hard-coded para enums — sempre via `TextChoices`
- Exceções de domínio dedicadas por app (`exceptions.py`)
- Filtros via `FilterSet` dedicados por app (`filters.py`)
- Paginação retorna `total_items`, `total_pages`, `current_page`, `page_size`, `data`
