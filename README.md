# 💃 DanceManager — Sistema de Gestão para Escola de Dança de Salão

> **Projeto 4 de Portfólio** — Full Stack + Cloud + IA + DanceMatch Engine  
> Python · FastAPI · React · TypeScript · PostgreSQL · AWS

---

## 📋 Visão Geral

O **DanceManager** é um sistema completo de gestão para escolas de dança de salão, com um diferencial central que não existe nos sistemas genéricos do mercado: o **DanceMatch Engine** — motor inteligente de balanceamento e formação de pares.

```
┌─────────────────────────────────────────────────────────────┐
│               DANCEMANAGER                                  │
│   Gestão + DanceMatch Engine + IA + Cloud                   │
├──────────┬──────────┬────────────┬──────────┬──────────────┤
│  Alunos  │Matrículas│  Financeiro│  Turmas  │  DanceMatch  │
│          │  Planos  │ Vencimentos│Frequência│    Engine    │
│  Status  │  Casal   │ Pagamentos │ Evolução │  Parceiros   │
│  Risco   │ Histórico│ Relatórios │  Eventos │  Rodízio     │
└──────────┴──────────┴────────────┴──────────┴──────────────┘
```

---

## 🕺 O Diferencial — DanceMatch Engine

A maioria dos sistemas de gestão de academia não entende a lógica de dança de salão:  
**"8 líderes + 8 seguidores" ≠ "16 vagas"**

O DanceMatch Engine resolve:

| Funcionalidade | Descrição |
|---|---|
| **Balanceamento** | Monitora ratio líder/seguidor em cada turma |
| **Formação de pares** | Algoritmo considera nível, histórico, compatibilidade |
| **Rodízio** | Multi-rounds sem repetir pares recentes |
| **Recomendação** | Sugere os melhores parceiros para cada aluno |
| **Lista de espera inteligente** | Respeita balanceamento ao promover alunos |

---

## 🏗️ Arquitetura

```
React + TypeScript (Frontend)
        │
        │ REST API + JWT
        ▼
FastAPI + Python (Backend)
        │
        ├── Módulos: alunos, matrículas, planos, turmas,
        │           financeiro, frequência, evolução,
        │           eventos, notificações, dashboard
        │
        ├── DanceMatch Engine (app/dancematch/)
        │   · balanceamento · formação de pares · rodízio
        │   · compatibilidade · recomendação de parceiros
        │
        ├── AI / Data Engine (app/ai/)
        │   · risco de evasão (rule-based → ML)
        │   · indicadores KPI
        │   · análise de frequência
        │
        └── Workers (APScheduler)
            · notificações de vencimento (diário 08:00)
            · alertas de evasão (diário 09:00)
            · lista de espera (a cada 30 min)
        │
        ▼
PostgreSQL (SQLAlchemy + Alembic)
        │
        ▼
AWS: EC2/ECS · RDS · S3 · SES · EventBridge · Lambda · CloudWatch
```

---

## 📁 Estrutura do Projeto

```
matricula/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── core/
│   │   │   ├── config.py            # Configurações (pydantic-settings)
│   │   │   ├── database.py          # SQLAlchemy engine + session
│   │   │   └── security.py          # JWT + bcrypt
│   │   ├── models/
│   │   │   └── models.py            # Todos os modelos SQLAlchemy
│   │   ├── api/v1/
│   │   │   ├── __init__.py          # Router principal
│   │   │   └── endpoints/
│   │   │       ├── auth.py          # Login + JWT
│   │   │       ├── alunos.py        # CRUD alunos
│   │   │       ├── matriculas.py    # Matrículas + plano casal
│   │   │       ├── planos.py        # Planos de ensino
│   │   │       ├── turmas.py        # Turmas + balanço
│   │   │       ├── financeiro.py    # Pagamentos
│   │   │       ├── frequencia.py    # Aulas + presença
│   │   │       ├── dancematch.py    # 🕺 DanceMatch Engine API
│   │   │       ├── evolucao.py      # Avaliação pedagógica
│   │   │       ├── eventos.py       # Workshops + bailes
│   │   │       ├── dashboard.py     # KPIs dashboard
│   │   │       └── notificacoes.py  # Histórico de notificações
│   │   ├── dancematch/
│   │   │   └── engine.py            # 🧠 Motor DanceMatch
│   │   ├── ai/
│   │   │   └── evasion.py           # 🤖 Risco de evasão + KPIs
│   │   ├── services/
│   │   │   ├── notificacao_service.py  # Email (SMTP/SES)
│   │   │   └── lista_espera_service.py # Promoção automática
│   │   └── workers/
│   │       └── scheduler.py         # APScheduler jobs
│   ├── alembic/                     # Migrations
│   ├── tests/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   └── env-example.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx                  # Routes + Auth guard
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx      # Auth state + JWT
│   │   ├── services/
│   │   │   └── api.ts               # Axios + interceptors
│   │   ├── types/
│   │   │   └── index.ts             # TypeScript interfaces
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── AlunosPage.tsx
│   │   │   ├── MatriculasPage.tsx
│   │   │   ├── TurmasPage.tsx
│   │   │   ├── FinanceiroPage.tsx
│   │   │   ├── DanceMatchPage.tsx
│   │   │   └── EvolucaoPage.tsx
│   │   └── components/
│   │       └── dashboard/Dashboard.tsx
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
│
└── docker-compose.yml
```

---

## 🚀 Como Executar

### Pré-requisitos
- Docker + Docker Compose
- ou: Python 3.12+ · Node 20+ · PostgreSQL 16+

### Com Docker (recomendado)

```bash
# 1. Clone
git clone https://github.com/maxhumberto/controlegestaomatricula.git
cd controlegestaomatricula

# 2. Configure as variáveis de ambiente
cp backend/env-example.txt backend/.env
# edite backend/.env com suas credenciais

# 3. Suba todos os serviços
docker-compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# Docs API: http://localhost:8000/docs
```

### Desenvolvimento local

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
cp env-example.txt .env        # configure o .env
alembic upgrade head           # cria as tabelas
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
# crie .env.local com: VITE_API_URL=http://localhost:8000/api/v1
npm run dev
```

---

## 🗄️ Banco de Dados

### Tabelas principais

| Tabela | Descrição |
|---|---|
| `usuarios` | Perfis: admin, recepção, professor, aluno |
| `alunos` | Cadastro completo + risco de evasão + dance score |
| `professores` | Cadastro de professores |
| `planos` | Planos de ensino (mensal, casal, avulso, personal) |
| `turmas` | Turmas com capacidade e balanceamento líder/seguidor |
| `matriculas` | Matrículas com suporte a plano casal |
| `historico_matriculas` | Auditoria de alterações de matrícula |
| `pagamentos` | Controle financeiro completo |
| `aulas` | Registro de aulas por turma |
| `frequencias` | Presença de alunos por aula |
| `pares_danca` | Histórico de parceiros de dança |
| `pares_aula` | Pares formados pelo DanceMatch por aula |
| `lista_espera` | Fila de espera por turma (com papel) |
| `evolucao_alunos` | Avaliação pedagógica por modalidade |
| `notificacoes` | Log de todas as notificações enviadas |
| `eventos` | Workshops e bailes com balanceamento |
| `inscricoes_eventos` | Inscrições em eventos |
| `logs_auditoria` | Log de ações do sistema |

### Migrations

```bash
# Criar nova migration
alembic revision --autogenerate -m "descricao"

# Aplicar
alembic upgrade head

# Reverter
alembic downgrade -1
```

---

## 🔌 API — Endpoints principais

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/api/v1/auth/login` | Autenticação JWT |
| GET | `/api/v1/alunos/` | Listar alunos |
| POST | `/api/v1/alunos/` | Cadastrar aluno |
| GET | `/api/v1/matriculas/` | Listar matrículas |
| POST | `/api/v1/matriculas/` | Nova matrícula (detecta turma lotada) |
| GET | `/api/v1/turmas/{id}/balanco` | Balanço líder/seguidor |
| GET | `/api/v1/dancematch/balanco/{turma_id}` | DanceMatch: balanço |
| POST | `/api/v1/dancematch/formar-pares/{turma_id}` | DanceMatch: gerar pares |
| GET | `/api/v1/dancematch/recomendar-parceiros/{aluno_id}` | DanceMatch: recomendação |
| GET | `/api/v1/dancematch/balanco-geral` | Balanço de todas as turmas |
| GET | `/api/v1/financeiro/` | Pagamentos |
| POST | `/api/v1/financeiro/{id}/confirmar` | Confirmar pagamento |
| POST | `/api/v1/frequencia/registrar` | Registrar presença |
| GET | `/api/v1/frequencia/aluno/{id}` | % de frequência |
| GET | `/api/v1/dashboard/` | KPIs gerais |
| POST | `/api/v1/dashboard/atualizar-risco` | Recalcular risco de evasão |
| POST | `/api/v1/notificacoes/disparar-vencimentos` | Disparo manual |

📖 **Documentação interativa:** `http://localhost:8000/docs` (Swagger UI)

---

## 🤖 DanceMatch Engine — Como funciona

```python
# 1. Verificar balanço da turma
GET /api/v1/dancematch/balanco/5
# → { "lideres": 8, "seguidores": 12, "status_balanco": "atencao" }

# 2. Formar pares para a aula (3 rodadas de rodízio)
POST /api/v1/dancematch/formar-pares/5?num_rounds=3
# → [{ "rodada": 1, "pares": [{"lider": {...}, "seguidor": {...}}] }]

# 3. Recomendar parceiros para um aluno
GET /api/v1/dancematch/recomendar-parceiros/42?turma_id=5&top_n=5
# → [{ "aluno_id": 7, "nome": "Maria", "nivel": "intermediario", "score": 0.87 }]
```

**Fórmula de compatibilidade:**
```
score = proximidade_nivel × 0.4 + frescor_historico × 0.6
```

---

## 🤖 IA — Risco de Evasão

**V1 (rule-based — já implementado):**
```
Score = dias_sem_comparecer (40%) + taxa_frequência (40%) + pagamento_atrasado (20%)
Score ≥ 55 → 🔴 Alto
Score ≥ 25 → 🟡 Médio
Score < 25 → 🟢 Baixo
```

**V2 (roadmap — scikit-learn):**
- Treinar modelo com dados históricos
- Features: frequência, pagamentos, renovações, engajamento
- Exportar modelo treinado como artefato

---

## 🔔 Notificações Automáticas

Executadas pelo APScheduler (ou Celery + Redis em produção):

| Trigger | Tipo | Canal |
|---|---|---|
| 7 dias antes do vencimento | Lembrete | E-mail |
| 3 dias antes do vencimento | Lembrete | E-mail |
| 1 dia antes do vencimento | Lembrete urgente | E-mail |
| Dia do vencimento | Aviso | E-mail |
| Após vencimento | Cobrança | E-mail |
| Risco de evasão alto | Reengajamento | E-mail |
| Vaga na lista de espera | Oportunidade | E-mail |

**Futuro:** WhatsApp API · Push notification · SMS

---

## 👤 Perfis de Usuário

| Perfil | Acesso |
|---|---|
| **Admin** | Completo |
| **Recepção** | Alunos, matrículas, pagamentos, turmas |
| **Professor** | Suas turmas, frequência, evolução de alunos |
| **Aluno** | Própria matrícula, plano, pagamentos, aulas |

---

## ☁️ Deploy AWS (V3)

```
EC2/ECS  →  FastAPI backend
RDS      →  PostgreSQL 16
S3       →  Fotos de alunos + relatórios PDF
SES      →  E-mail transacional
EventBridge → Trigger diário para Lambda
Lambda   →  Notificações serverless
CloudWatch → Logs + alertas
```

---

## 📊 Roadmap

### ✅ V1 — MVP (implementado neste projeto)
- [x] Autenticação JWT + perfis
- [x] CRUD alunos, matrículas, planos, turmas
- [x] Plano casal
- [x] Controle financeiro
- [x] Frequência
- [x] DanceMatch Engine (balanceamento + pares + compatibilidade)
- [x] Lista de espera automática
- [x] Risco de evasão (rule-based)
- [x] Notificações por e-mail (SMTP/SES)
- [x] Dashboard com KPIs
- [x] Scheduler automático (vencimentos, evasão, lista espera)

### 🚧 V2 — Sistema profissional
- [ ] Área do aluno (mobile-friendly)
- [ ] Relatórios PDF (Pandas + ReportLab)
- [ ] Dance Score gamificado
- [ ] Upload de fotos (AWS S3)
- [ ] Gestão completa de eventos/workshops
- [ ] Auditoria completa de ações

### 🔮 V3 — Diferencial IA + Cloud
- [ ] ML risco de evasão (scikit-learn)
- [ ] Recomendação de turmas por perfil
- [ ] WhatsApp API
- [ ] Gateway de pagamento (PIX/checkout)
- [ ] CI/CD (GitHub Actions → AWS)
- [ ] Monitoramento CloudWatch
- [ ] Assistente de consultas (LLM)

---

## 💰 Estimativa de Valor Comercial

| Versão | Escopo | Valor estimado |
|---|---|---|
| Básica | Alunos, matrículas, turmas, pagamentos | R$ 4.000–6.000 |
| Profissional | + frequência, casal, dashboard, notificações | R$ 7.000–10.000 |
| Completa | + área do aluno, financeiro, automações | R$ 10.000–15.000 |
| Avançada | + IA, AWS, integrações externas | R$ 15.000–25.000+ |

**Manutenção mensal:** R$ 300–700/mês  
*Custos AWS/hospedagem são de responsabilidade do contratante.*

---

## 🛠️ Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy, Pydantic, Alembic |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Banco | PostgreSQL 16 |
| Frontend | React 18, TypeScript, Vite, React Router |
| Scheduler | APScheduler (dev) / Celery + Redis (prod) |
| Relatórios | Pandas, Matplotlib, ReportLab |
| Email | SMTP / Amazon SES |
| Cloud | AWS (EC2, RDS, S3, SES, Lambda, EventBridge) |
| Container | Docker, Docker Compose |

---

## 👨‍💻 Autor

**Humberto** — Portfólio DIO · Formação Cloud com IA

---

*Sistema desenvolvido como Projeto 4 de portfólio — demonstra Python + FastAPI + React + PostgreSQL + algoritmos de matching + IA + AWS.*
