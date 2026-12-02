# 🏛️ Arquitetura e Decisões Técnicas — G7

## Registro complementar #266 — decisões aprovadas pelo PO

**Estado: aprovado**, fonte decisões A–F e execuções dos Blocos 1–8 nesta sessão.
Este registro atualiza os fluxos afetados e não promove ADRs não relacionados.
FastAPI, SQLAlchemy síncrono, psycopg2, Alembic e PostgreSQL (ADR 01) permanecem.

**Contexto e decisão.** Sessões e origens preservam a #279 integrada. Limitador
genérico usa PostgreSQL UNLOGGED, incremento atômico, HMAC, capacidade global e
políticas por operação/papel. Autenticação fecha na falha; avaliação segue com
alerta; denúncia usa contenção local por processo; fila não tem bypass e ações
urgentes preservam autorização. Sem IP nas chaves. Limites são **PROVISÓRIOS,
pendentes de validação (item 4)**. Instâncias no mesmo escritor compartilham
contadores; UNLOGGED pode perdê-los em crash/failover. Observe não garante cota.

**Dados e descarte.** Migrações 20261117_01–03 são aditivas ao histórico. Conta
excluída mantém ID/e-mail/datas e estado derivado, sem nome, senha, sessões/tokens
ou papéis ativos; e-mail reservado impede reativação por recadastro. Avaliações
excluídas deixam agregados e comentários públicos imediatamente e são purgadas
após janela padrão configurável de sete dias. Comentários removidos/retirados
seguem janela; rejeição de comentário pendente apaga texto e mantém metadados,
sem rejeitar os critérios da avaliação. Denúncias encerradas ficam fora da fila
ativa e permanecem até purga do conteúdo. Cascatas são explícitas na transação,
protegidas por FKs. Essa decisão substitui, neste escopo, a exclusão imediata de
denúncias e o descarte que apenas esvaziava texto em versões antigas.

**Registros e jobs.** Tabela privada de acesso, sem interface/endpoint, registra
mutações, UTC, operação, ID interno quando resolvido, peer ASGI, encaminhamento
bruto NÃO confiável, resultado e UUID de requisição. Sem corpo/query/cookie/token,
senha, nome ou e-mail. Seis meses corridos configuráveis e purga pelo processo
existente `descarte-moderacao`, que também limpa credenciais e contadores vencidos.
Console não registra links sensíveis nem em DEBUG. Escrita de acesso é separada;
falha gera evento mínimo e pode deixar lacuna operacional.

**Consequências e pendências.** Rollback não recupera dados apagados e exige parar
API/job; guarda de IDs/datas de conta durante reaplicação não é backup. No Compose,
`--no-proxy-headers` preserva peer; topologia efetiva, HTTPS/cookies, banco e
execução contínua dos jobs na hospedagem estão **pendentes de validação**.
Base/prazo da conta mínima, metadados, premissa do Marco Civil e incidentes também
permanecem **pendentes de validação**. Canal segue DESATIVADO. Backup automático
diário e arquivo semestral estão planejados; ensaio sintético não comprova produção.

**Referências.** [Pendências](seguranca/validacoes-pendentes-266.md),
[manutenção](operacao/manutencao.md), [retenção](seguranca/retencao-bloco-5.md),
[registros](seguranca/acessos-bloco-6.md) e evidências por bloco na PR #280,
continuação autorizada da #279. A #266 não é declarada concluída.

## Canal de solicitações — RF25

Modelo aditivo aprovado por Nicolas em 15/11/2026: solicitações e histórico separados das
avaliações/moderação. `solicitacoes_titulares` tem UUID aleatório, hash da chave secreta,
categoria, alvo, descrição, evidência textual e data. Cada solicitação possui N eventos em
`eventos_solicitacoes`: UUID, FK de solicitação, tipo, texto, data e FK opcional do atendente
em `usuarios`. Complementos públicos não vinculam conta estudantil. Nenhum cadastro,
avaliação ou privilégio de moderação é alterado pelo canal.

A FK de solicitação tem índice para leitura do histórico; PKs sustentam consulta direta.
Fatos permanecem em sua entidade (sem copiar nome/e-mail de atendentes). Exclusão é
restrita pelas FKs; política de descarte e coordenação com backups dependem da #262.
API segue router/service/repository já existentes, com schemas públicos e internos
distintos. Configuração de UUIDs separa leitores de atendentes. Operação detalhada em
[canal de solicitações](canal-titulares.md).

Sistema de avaliação de professores e disciplinas da UnB.
Requisitos em [`requisitos.md`](requisitos.md).

> **Estado:** ADR 01 aprovado na revisão do PR #55; ADR 02 validado por Nicolas e Vinicius
> em 13/09/2026; ADR 03 validado pelo grupo para a Release 1. Os demais ADRs permanecem
> propostas arquiteturais. Regras de produto aprovadas e sua rastreabilidade estão em
> `requisitos.md`; sua aprovação não promove automaticamente os ADRs.

---

## 1. Visão geral

```mermaid
flowchart LR
    subgraph Fonte["Fonte pública"]
        SIGAA[SIGAA - páginas públicas]
    end

    subgraph Coleta["Importação"]
        SCRAPER[Scraper por departamento]
    end

    subgraph Persistencia["Persistência"]
        DB[(PostgreSQL)]
    end

    subgraph Backend["Backend"]
        API[FastAPI]
        AGG[Camada de agregação]
        AUTH[Autenticação e confirmação de e-mail]
    end

    subgraph Consumo["Consumo"]
        WEB[Frontend Next.js]
    end

    SIGAA --> SCRAPER
    SCRAPER --> DB
    DB --> AGG
    AGG --> API
    AUTH --> API
    API --> WEB
```

O scraper **grava dados institucionais** no banco; a API **consulta esse catálogo**
e também persiste contas, sessões, avaliações e moderação. Nenhum endpoint dispara importação em
tempo real, para que a resposta ao usuário não dependa da disponibilidade do SIGAA.

---

## 2. Arquitetura em camadas do backend

```
backend/app/
├── routers/         # endpoints FastAPI
├── schemas/         # Pydantic — validação de entrada e saída
├── services/        # casos de uso e orquestração
├── domain/          # regras de agregação (fato x opinião), puras e testáveis sem banco
├── repositories/    # consultas e persistência via SQLAlchemy
├── models/          # entidades relacionais
├── scrapers/        # importação do SIGAA
└── core/            # configuração, segurança, sessão de banco
```

A separação atende ao **RNF06**. A camada `domain/` existe para que as regras de agregação
sejam testáveis sem banco ativo — são a lógica mais sujeita a erro do sistema.

Entidades de domínio em português (`Avaliacao`, `Professor`, `Disciplina`), estrutura técnica
em inglês, conforme convenção já definida no `CLAUDE.md`.

---

## 3. Diagrama Entidade-Relacionamento

```mermaid
erDiagram
    USUARIOS ||--o{ AVALIACOES : "registra"
    UNIDADES ||--o{ TURMAS : "oferta"
    PROFESSORES }o--o{ TURMAS : "leciona"
    DISCIPLINAS ||--o{ TURMAS : "e ofertada em"
    PROFESSORES ||--o{ AVALIACOES : "recebe"
    DISCIPLINAS ||--o{ AVALIACOES : "contextualiza"
```

A avaliação referencia **professor e disciplina juntos**, não a turma. O aluno avalia como
aquele professor ensina aquela matéria; se ele leciona a mesma disciplina em vários
semestres, as avaliações se acumulam no mesmo par.

`TURMAS` existe para saber **quais professores oferecem quais disciplinas** — é o que
alimenta a comparação (RF12).

---

## 4. Modelo relacional

O modelo abaixo retrata a Release 1. O detalhamento de requisitos da R2 na #154
não adiciona automaticamente campos, tabelas ou privilégios a este modelo.
A evolução efetivamente integrada está referenciada na subseção RF20–RF22 abaixo;
as tabelas da R1 são preservadas como recorte histórico.

### `usuarios`
| Campo | Tipo | Observação |
|---|---|---|
| `id` | UUID, PK | |
| `nome` | VARCHAR(100) | |
| `email` | VARCHAR(150), UNIQUE | Domínio institucional da UnB |
| `password_hash` | VARCHAR(255) | Hash forte (RNF03) |
| `termos_versao` | VARCHAR(32), nullable | RF26: versão da ciência no novo cadastro; NULL nas contas anteriores |
| `termos_ciencia_em` | TIMESTAMPTZ, nullable | RF26: instante gerado pelo servidor; CHECK exige o par completo ou ambos NULL |
| `email_confirmado` | BOOLEAN | Avaliação só é aceita se verdadeiro |
| `created_at` | TIMESTAMPTZ | |

Não são armazenados matrícula, CPF nem os demais dados pessoais do documento do histórico
(RF01, RNF01 revalidado na #308). Dados acadêmicos só entram no servidor para finalidade
definida em requisito próprio, com consentimento específico e revogável. Na Release 3, o
RF28 acrescenta o par nulo `pendencias_consentimento_versao` e
`pendencias_consentimento_em`, com CHECK de par completo, como no RF26.

### `email_confirmation_tokens`
`id` (UUID, PK), `usuario_id` (FK), `token_hash` (VARCHAR(64), UNIQUE),
`expires_at`, `used_at` opcional e `created_at` (TIMESTAMPTZ). O token aberto nunca é
persistido; cada link é de uso único e expira em 24 horas.

### `sessoes_usuario`
`id` (UUID, PK), `usuario_id` (FK), `token_hash` (VARCHAR(64), UNIQUE), `expires_at` e
`created_at` (TIMESTAMPTZ). O navegador recebe o token aberto aleatório, enquanto o banco
persiste somente seu hash. Cada atividade que passa pela dependência de autenticação renova
`expires_at` por sete dias; consultas públicas não renovam sessão.

### `unidades`
`id` (UUID, PK), `fonte`, `codigo`, `identificador_externo`, `nome`.

### `professores`
`id` (UUID, PK), `nome`, `nome_normalizado`, `departamento`, `siape` opcional,
`identidade_origem` opcional e `identidade_confirmada`.

### `disciplinas`
`id` (UUID, PK), `codigo` (UNIQUE), `identificador_externo` opcional, `nome`,
`nome_normalizado`, `departamento`, `creditos`.

`departamento` é o que permite a busca entre departamentos do RF07 — e é por isso que a
importação precisa cobrir todos eles (RF17).

### `turmas`
`id` (UUID, PK), `fonte`, `unidade_id` (FK), `disciplina_id` (FK), `codigo`,
`semestre`, `ativa` e `ultima_observacao_em`. A identidade é
`UNIQUE(fonte, unidade_id, semestre, disciplina_id, codigo)`.

O vínculo docente é mantido na tabela associativa `turmas_professores`. Uma turma pode ter
zero, um ou vários docentes. Docentes não integram a identidade da turma; uma alteração na
oferta sincroniza os vínculos sem criar outra turma.

### `avaliacoes`
| Campo | Tipo | Natureza |
|---|---|---|
| `id` | UUID, PK | |
| `usuario_id` | FK → usuarios | |
| `professor_id` | FK → professores | |
| `disciplina_id` | FK → disciplinas | |
| `didatica` | SMALLINT (1–5) | Opinião |
| `dificuldade` | ENUM (`FACIL`, `MEDIO`, `DIFICIL`) | Opinião |
| `chamada` | BOOLEAN | Fato |
| `disponibiliza_material` | BOOLEAN | Fato |
| `qualidade_material` | ENUM (`RUIM`, `MEDIO`, `BOM`) (NULL se `disponibiliza_material=false`) | Fato + opinião |
| `recomenda` | BOOLEAN | Opinião |
| `created_at` | TIMESTAMPTZ | |
| `updated_at` | TIMESTAMPTZ | Atualizado em substituição |

**Constraint:** `UNIQUE(usuario_id, professor_id, disciplina_id)` — implementa o RF03 no
banco, e não apenas na aplicação.

**Release 3 (RF30):** `semestre` VARCHAR(6), nula, com CHECK do formato `AAAA.N` (N = 1 ou
2). Migração aditiva; avaliações anteriores ficam sem semestre. A constraint acima não muda.

### `disciplinas_declaradas` (Release 3, RF28)
`id` (UUID, PK), `usuario_id` (FK → usuarios, `ON DELETE CASCADE`), `disciplina_id` (FK →
disciplinas), `professor_id` (FK → professores, nula) e `created_at`. Unicidade por dois
índices parciais: `(usuario_id, disciplina_id, professor_id)` com professor e
`(usuario_id, disciplina_id)` sem professor. Guarda só disciplina e professor opcional:
sem matrícula, CPF, IRA, menção, situação, semestre ou turma. Visível só para a própria
pessoa, nunca em agregado, e apagada na hora ao remover o item, revogar o consentimento ou
excluir a conta. Contrato em `specs.md`, seção 13.

### Limites para a evolução de RF20–RF22

As regras de produto estão definidas em [`requisitos.md`](requisitos.md), no detalhamento
de RF20–RF22 e nas decisões R2-DEC-01 a R2-DEC-15. A implementação deve
representar versões publicadas e substitutos pendentes sem contornar suspensão, separar
denúncias autenticadas/anônimas, restringir ações a moderadores designados e preservar
os cinco critérios. Também deve cumprir a retenção/descarte definidos pela fonte,
sem transformar registros privados em arquivo permanente de texto ou denúncias encerradas.

A evolução #239 autoriza triagem automática de textos novos/substitutos quando habilitada; casos sinalizados ou indisponíveis continuam humanos. A lista do filtro é
pendente e a IA é objetivo futuro condicionado, sem aprovação de tecnologia/provedor.
**Estado integrado — fontes:** a [PR #191](https://github.com/unb-mds/2026-02-UnDb/pull/191)
entregou a base RF20 (`4126897`); a
[PR #192](https://github.com/unb-mds/2026-02-UnDb/pull/192) entregou RF21/RF22
(`81e54be`), incluindo modelo físico, contratos, concessão/revogação operacional
de moderador e descarte contínuo. O
[contrato publicado](estudos/alinhamento-denuncias-issues-160-161.md#resolucao-pelo-po-e-contrato-de-implementacao)
é a referência técnica dessas entregas; não há detalhamento pendente dessas APIs.
As interfaces #159/#162/#193 e a verificação técnica #163 também foram integradas;
as PRs, hashes e limites constam da [matriz R2](releases/2.0.0-reconciliacao.md).
Esta atualização registra entregas verificadas, sem criar ADR ou aprovar propostas.

---

## 5. Fluxo de importação e ciclo de dados do SIGAA

O fluxo da integração SIGAA é totalmente desacoplado da API: nenhum endpoint realiza requisições ao SIGAA em tempo real (RF19). A coleta é executada em processos independentes (CLI / cron) e persiste dados no PostgreSQL, que são então lidos pelos repositories para servir a API HTTP consumida pelo frontend.

```mermaid
sequenceDiagram
    participant Cron as Cron / Operador
    participant Cmd as Comando (app.commands)
    participant Svc as Servico (importacao_service)
    participant Scraper as Scraper HTTP (sigaa_poc)
    participant SIGAA as SIGAA publico
    participant DB as PostgreSQL
    participant API as API FastAPI
    participant Web as Frontend Next.js

    Note over Cron,SIGAA: 1. Coleta e Persistencia (Fora da API)
    Cron->>Cmd: Executa importar_sigaa_agendado
    Cmd->>Svc: Dispara importacao (ano/periodo)
    Svc->>DB: Cria registro "em_andamento" em importacao_execucoes
    Svc->>Scraper: Coleta ofertas por unidade
    Scraper->>SIGAA: POST com ViewState e cookies JSF (ate 3 tentativas)
    SIGAA-->>Scraper: HTML com tabela de turmas
    Scraper->>Scraper: Parse e validacao de contagem
    Scraper-->>Svc: Lista de ofertas da unidade
    Svc->>DB: Salva ofertas (transacao por unidade + savepoint)
    Svc->>DB: Inativa ausentes se coleta 100% integra
    Svc->>DB: Atualiza status ("sucesso"/"falha") e contadores no historico

    Note over DB,Web: 2. Consulta e Consumo em Producao
    Web->>API: GET /api/professores ou /api/disciplinas
    API->>DB: Consulta dados institucionais persistidos
    DB-->>API: Registros sincronizados
    API-->>Web: Resposta JSON para interface
```

### Regras estruturais da integração

- **Isolamento de falhas (RNF07):** falha em um departamento não interrompe o processamento dos demais.
- **Transacionalidade e savepoints:** cada unidade roda em sua própria transação; cada oferta é isolada por savepoint (`db.begin_nested()`).
- **Inativação condicional:** turmas ausentes no retrato do período só são marcadas como inativas (`ativa=false`) se a coleta da unidade for 100% íntegra (sem erros e com total validado contra o rodapé do SIGAA). Coletas parciais preservam as turmas anteriores.
- **Identidade provisória de docentes:** como a página pública não fornece SIAPE, cada docente recebe identidade provisória associada à sua ocorrência de turma (`SIGAA:UNIDADE:PERIODO:COMPONENTE:TURMA:NOME_NORMALIZADO`). Homônimos não são unidos silenciosamente.
- **Auditoria permanente:** todas as execuções agendadas registram timestamps, contadores, status (`sucesso`/`falha`), mensagens de erro e detalhamento JSON em `importacao_execucoes`.

Para o procedimento detalhado e exemplo reproduzível de teste, consulte [`importacao-sigaa.md`](importacao-sigaa.md). Para a política de agendamento no cron, variáveis de ambiente e consultas de auditoria, consulte [`operacao-importacao-sigaa.md`](operacao-importacao-sigaa.md).

---

## 6. Estrutura de pastas

```
2026-02-UnDb/
├── backend/
│   ├── app/           # ver seção 2
│   ├── alembic/       # migrações
│   └── tests/
├── frontend/          # Next.js
├── docs/              # requisitos.md, arquitetura.md
├── skills/            # skills canônicas do projeto
├── docker-compose.yml
└── README.md
```

A separação `backend/` e `frontend/` no topo atende à exigência de separação entre front e
back que motivou a saída do Django.

---

## 7. Decisões arquiteturais (ADRs)

O [catálogo e guia de manutenção](adrs/index.md) reúne os estados registrados,
o [template para novos ADRs](adrs/template.md) e a
[estratégia de qualidade proposta (ADR 09)](adrs/09-estrategia-qualidade.md).
Os ADRs 01–08 abaixo mantêm seus textos e referências históricos; a divergência
entre o resumo inicial e os estados individuais de 07/08 está explicitada no catálogo.

### ADR 01 — SQLAlchemy + Alembic como ORM e ferramenta de migração

**Contexto.** O RNF05 exige que toda alteração de schema seja feita por migração versionada.
A proposta anterior do projeto era Tortoise ORM, escolhida por semelhança sintática com o
ORM do Django.

**Decisão.** Adotar SQLAlchemy síncrono como ORM, `psycopg2` como driver PostgreSQL e
Alembic para migrações. A conexão usa
`postgresql+psycopg2://usuario:senha@host:porta/banco`. A decisão foi aprovada durante a
revisão do PR #55 em 11/09/2026 e substitui a proposta de Tortoise ORM.

**Justificativa.** O Alembic é a ferramenta madura de migração no ecossistema; o equivalente
no Tortoise (Aerich) tem adoção e maturidade menores, e migração é justamente o ponto que o
RNF05 exige. Dois outros grupos da mesma turma (G3 e G9) usam a mesma combinação, o que dá
suporte de pares durante o semestre. O volume de material público sobre SQLAlchemy também
melhora a qualidade do código gerado com assistência de IA, prática adotada no projeto.

**Consequência.** Curva de aprendizado maior que a do Tortoise, especialmente em sessão e
mapeamento declarativo. O argumento de familiaridade com Django perde peso porque a migração
ocorreu ainda na fase de scaffold — o time tem familiaridade com o conceito de ORM, não com
os idiomas específicos do ORM do Django.

---

### ADR 02 — Next.js e Tailwind CSS no frontend

**Estado.** Validada e aprovada por Nicolas e Vinicius em 13/09/2026.

**Contexto.** O frontend estava indefinido. A proposta inicial era HTML, CSS e JavaScript
puros consumindo a API por `fetch`.

**Decisão.** Adotar **Next.js** combinado com **Tailwind CSS**.

**Justificativa.** Os cinco critérios de avaliação aparecem em três telas distintas — detalhe
da professora, comparação e formulário. Sem componentização, a mesma estrutura seria duplicada
em três lugares. A tabela de comparação com ordenação (RF12, RF13) também depende de estado
de interface. O uso de Tailwind CSS acelera a estilização padronizada e responsiva através de 
classes utilitárias, garantindo consistência visual ágil e sem a necessidade de gerenciar arquivos 
CSS globais complexos. Além do ganho técnico, o aprendizado de um ecossistema moderno em React 
é objetivo declarado do time, alinhando-se às escolhas dos grupos G3 e G9.

**Consequência.** A execução com servidor Next.js exige runtime Node; uma exportação
estática (`output: 'export'`) dispensa esse runtime na hospedagem, mas limita recursos
dinâmicos. A escolha entre esses modos e a containerização pertencem à #36 (ADR 08),
não à aprovação da stack na #28. Tailwind CSS 4 é compilado pelo plugin
`@tailwindcss/postcss`, já configurado em `frontend/postcss.config.mjs`.

**Evidência.** Nicolas e Vinicius validaram a escolha em 13/09/2026. Como a decisão foi
considerada simples pelos responsáveis, não foi necessária uma consulta adicional ao grupo.
O registro da validação está vinculado à Issue #28.

---

### ADR 03 — Identificação por e-mail institucional confirmado

**Estado.** Validada pelo grupo para a Release 1 em reunião presencial de 09/09/2026. A
decisão será reavaliada na validação geral da release e poderá ser refinada para a Release 2.

**Contexto.** O RF03 exige impedir avaliação duplicada, o que requer identificar o avaliador.
O sistema expõe publicamente avaliações sobre pessoas identificáveis pelo nome, o que torna
a origem das avaliações uma questão de credibilidade e não apenas de integridade de dados.

**Decisão.** Cadastro com nome, e-mail e senha, restrito ao domínio `@aluno.unb.br`, com
confirmação por link antes de a conta poder avaliar. A consulta permanece pública. A sessão
é armazenada no servidor e identificada por valor aleatório em cookie `HttpOnly`,
`SameSite=Lax` e `Secure` em produção. Ela expira após sete dias consecutivos de inatividade;
atividade válida renova esse prazo, e o logout invalida a sessão no servidor e remove o
cookie. Nenhum dado acadêmico é armazenado.

**Justificativa.** Cadastro com e-mail livre resolveria a duplicata, mas permitiria que
qualquer pessoa fora da universidade avaliasse professores da UnB — inclusive de forma
coordenada. A restrição de domínio responde diretamente à preocupação levantada sobre
exposição de professores, sem exigir matrícula ou histórico, preservando o RNF01.

**Consequência.** Exige infraestrutura de envio de e-mail e token de confirmação com
expiração, incluindo em ambiente de desenvolvimento, além de armazenamento persistente das
sessões no backend. Ex-alunos sem acesso ao domínio aceito e outros vínculos institucionais
não conseguem concluir o cadastro na Release 1.

**Decisão complementar aprovada em 19/09/2026.** Resend é o provedor de produção, isolado
por uma interface interna de envio. O desenvolvimento usa um adaptador `console`, que
simula envio sem imprimir destinatário ou link. O link expira em 24 horas,
usa token opaco aleatório de uso único e somente seu hash é persistido. Senhas usam
Argon2id. Cadastro repetido recebe a mesma resposta genérica `202`, sem revelar a
existência da conta. A confirmação é acionada por `POST` depois que a página do frontend
recebe o token, evitando que pré-visualizadores consumam o link por uma requisição `GET`.

Na Release 1, a confirmação é demonstrada exclusivamente pelo adaptador `console`. O envio
real para endereços arbitrários depende de domínio remetente verificado no Resend e fica
planejado para ativação na Release 2; essa era a dependência da entrega R1 e não
bloqueava os testes locais. Como evidência operacional posterior, a
[#165](https://github.com/unb-mds/2026-02-UnDb/issues/165) foi encerrada após
recebimento institucional, confirmação e login em 09/11/2026. Isso não aprova uma
nova estratégia arquitetural nem conclui as issues ainda abertas de hospedagem
#169, banco #170 e verificação da publicação #171.

**Evidência.** Reunião presencial de 09/09/2026 nas mesas do UAC, convocada pelo grupo de
WhatsApp. Participaram Nicolas, Vinicius, Gabriel, Tiago e Warlley; Yasmin não participou.

---

### ADR 04 — Separação entre critérios de fato e de opinião no modelo

**Contexto.** Dos cinco critérios, dois descrevem fatos verificáveis (chamada e
disponibilização de material) e três expressam opinião.

**Decisão.** Tratar as duas naturezas com regras de agregação distintas: fato agrega por
maioria e admite estado "conflitante"; opinião agrega por média, moda ou percentual.

**Justificativa.** Divergência entre opiniões é legítima e informativa. Divergência sobre um
fato significa que alguém está errado, e exibir a média de um fato produziria um resultado
sem sentido. Tratar as duas naturezas da mesma forma degradaria a informação.

**Consequência.** A camada de agregação precisa conhecer a natureza de cada critério, o que
justifica isolá-la em `domain/` com testes próprios.

---

### ADR 05 — Ordenação exclusivamente pelo percentual de recomendação

**Contexto.** A comparação entre professores (RF12) exige um critério de ordenação, e os
cinco critérios usam escalas incompatíveis entre si.

**Decisão.** Ordenar exclusivamente pelo percentual de recomendação. Não criar índice
composto ponderando os cinco critérios.

**Justificativa.** Qualquer ponderação entre os critérios seria arbitrária — não existe
pesquisa que estabeleça o peso relativo de cada um, e a hipótese sobre quais fatores são
decisivos permanece explicitamente não validada.

**Consequência.** A interface não exibirá "nota geral" do professor, ainda que essa seja a
solicitação intuitiva. A ausência é deliberada.

---

### ADR 06 — Ausência de verificação de matrícula, assumida explicitamente

**Contexto.** O escopo original previa impedir que um aluno avaliasse disciplina que não
cursou. O histórico de matrícula por aluno não está disponível em página pública do SIGAA.

**Decisão.** Não implementar verificação de matrícula no Release 1. A integridade se apoia em
identificação institucional (ADR 03) e bloqueio de duplicata (RF03).

**Justificativa.** A alternativa exigiria acesso autenticado ao SIGAA em nome do aluno, o que
está fora do escopo do projeto e do precedente técnico da disciplina.

**Consequência.** Um aluno da UnB pode avaliar um professor que nunca teve. A limitação é
conhecida e assumida, e não deve ser contornada por heurística não verificável.

---

### ADR 07 — Identidade institucional e sincronização do SIGAA

**Estado.** Aprovada pelo responsável do projeto em 17/09/2026 para a Issue #25.

**Contexto.** A fonte pública pode publicar turmas sem docente, com múltiplos docentes e
sem SIAPE. Nome não é identidade segura, e uma coleta parcial não permite concluir que uma
turma desapareceu.

**Decisão.** Turma possui identidade estável independente dos docentes e se relaciona com
eles em N:N. Docentes sem SIAPE recebem identidades provisórias por ocorrência, sem união
automática de homônimos. A importação sincroniza por unidade/período e somente inativa
ausências depois de validar o retrato completo.

**Consequência.** Uma mesma pessoa sem SIAPE pode permanecer em mais de uma identidade
provisória até reconciliação explícita. Essa duplicidade controlada é preferível a atribuir
avaliações a um homônimo. Agendamento e histórico durável ficam fora da API e pertencem à
#26.

---

### Evolução do ADR 07 — RF23 / #207, autorizada em 11/11/2026

Nicolas autorizou nesta conversa a implementação da associação institucional e
fila de dúvidas. Além da ocorrência provisória, o importador consulta a busca
global de docentes e seus perfis. Nome completo único, disciplina/código/ID de
componente e semestre compatíveis permitem reutilizar a identidade do perfil.
Homônimos e consultas incompletas não geram associação automática.

`identidades_docentes` mantém identificador do perfil → UUID canônico (ambos
únicos). `pendencias_identidade` preserva chave de ocorrência única, contexto,
fonte/candidatos, estado e versão; também documenta associações automáticas já
aplicadas. `decisoes_identidade` registra as decisões humanas com responsável,
justificativa e versão. Esses dados não contêm valores individuais de avaliações.
O campo de perfil não altera silenciosamente o SIAPE/identidade_confirmada existente.

A API, com o novo papel `usuarios.reconciliador`, registra decisões e consulta
prévia; não adquire escrita administrativa no catálogo. O importador aplica
vínculos que não movem dependentes. A rotina administrativa reutiliza a #223
para unir UUIDs em manutenção, revalidando todo o grupo e recusando colisões.
Um advisory lock transacional serializa decisões/importações de identidades;
as uniões mantêm os locks e a janela sem escritores exigidos pela #223.

Ausência em consultas atuais não desfaz identidades históricas. Avaliações,
versões e privacidade mantêm as regras vigentes. A associação é inferência
institucional com o risco residual debatido e aceito na conversa; não é união
por nome nem uma prova direta de identidade por turma. Documentação operacional:
[identidades docentes](identidades-docentes.md).

### Evolução híbrida do ADR 07 — autorizada em 13/11/2026

O PO aprovou o modelo híbrido e aceitou o risco residual de homônimos sem perfil
encontrado na mesma unidade. A associação institucional tem precedência. Busca
completa sem candidato ou histórico sem confirmação da disciplina permite chave
provisória `(nome_normalizado, unidade)` em `identidades_locais`, separada do
identificador de perfil e da chave de ocorrência. A ampliação aprovada após a
investigação das 41 pendências permite revisão explícita de múltiplos perfis e
consultas inconclusivas. Os candidatos ficam preservados na ocorrência aplicada;
novas ocorrências só reutilizam o conjunto exato revisado. Indisponibilidade pode
reutilizar uma associação local existente, sem declarar perfil ausente. Decisões humanas de separação e conflitos conhecidos prevalecem.

A chave local reaproveita UUID entre turmas e semestres da mesma unidade. Quando
surge perfil verificável, o mesmo UUID pode ser promovido; se já existe outro
UUID institucional, agendar manutenção. Ao reunir um destino que já possui aliases,
redirecionar seus aliases ao destino final na mesma transação, sem criar cadeias.

A rotina administrativa valida identidades e colisões em conjuntos, move vínculos
em lote e confirma cada grupo separadamente, sob os locks existentes. Isso permite
progresso durável e retomada após interrupção. Um grupo bloqueado não descarta dados;
falha inesperada desfaz apenas o grupo atual. Backup validado, janela sem escritores
e verificações posteriores continuam exigidos. Não há alteração de stack ou nova
dependência. Documentação operacional: [identidades docentes](identidades-docentes.md).

### ADR 08 — Execução e containerização do frontend

**Estado.** Aprovado pelo responsável em 19/09/2026, após revisão do resumo da
implementação e das validações, com autorização explícita para publicar a PR e fechar
a Issue #36. A aprovação desta estratégia não promove a skill Docker nem substitui
a revisão da PR antes do merge.

**Contexto e evidências.** Next.js + Tailwind foram aprovados na #28 (ADR 02), e a estrutura
da #29 entrou pela PR #95. O Compose de backend e PostgreSQL foi integrado pela PR #93
(#34). As PRs #96 e #98 adicionaram buscas no navegador e páginas de detalhe, comparação
e avaliação agregada que consultam a API no servidor. As rotas com `[id]` e
`[disciplinaId]` não têm `generateStaticParams`; seus dados mudam com a importação e as
avaliações. O backend continua responsável por persistência, contratos e regras de negócio.

**Solução implementada.** Manter servidor Next.js e incluir `frontend` no Compose desta
fase. Para edição local, usar `npm run dev`; para verificar o build fora do Docker,
`npm run build` seguido de `npm run start`. No Docker, gerar `output: 'standalone'`
por meio de `BUILD_STANDALONE=true` e executar o servidor mínimo com Node.js 24 em imagem
oficial Debian slim. O build inclui Tailwind/PostCSS; o runtime inclui o servidor rastreado,
`public/` e `.next/static/`, executando como usuário sem privilégios. A composição serve
um build otimizado para integração local, sem definir infraestrutura pública de produção.

**Alternativas e justificativa.**

| Alternativa | Consequência para o estado atual |
|---|---|
| Servidor Node + standalone (implementada) | Preserva as rotas e consultas por requisição e reduz o conteúdo da imagem final; exige um processo Node em execução |
| Exportação estática | Dispensa Node na hospedagem, mas exige enumerar rotas no build ou reformular a navegação e as consultas atuais; dados renderizados no build exigiriam regeneração e novos IDs não teriam páginas automaticamente |
| Frontend somente fora do Docker | Continua útil para edição, mas não oferece inicialização conjunta e ambiente de runtime reproduzível com API e banco |

A exportação estática não é equivalente a servir o build atual: rotas dinâmicas sem
`generateStaticParams` e renderização por requisição não são suportadas nesse modo.
Não é necessário mudar stack, contratos ou telas para containerizar a execução existente.
Ver [exportação estática](https://nextjs.org/docs/app/guides/static-exports) e
[output standalone](https://nextjs.org/docs/app/api-reference/config/next-config-js/output).

**Comunicação e configuração.** O navegador usa `NEXT_PUBLIC_API_URL`, pública e fixada
no build (padrão `http://localhost:8000`). O servidor usa `API_INTERNAL_URL`, privada ao
runtime (Compose: `http://backend:8000`), com fallback para a URL pública fora do Docker.
Isso evita que `localhost` dentro do container aponte para o próprio frontend ou que o
navegador tente resolver o nome interno `backend`. CORS continua configurado no FastAPI
por `CORS_ORIGINS`; o frontend não acessa o banco diretamente nem recebe suas credenciais.

**Consequências e limites.** A imagem precisa ser reconstruída após alteração de código ou
URL pública. `.env*`, dependências locais e builds do host não entram no contexto Docker.
O build requer internet para npm e fontes Geist, mas não requer a API ativa. O health check
do frontend verifica HTTP; `depends_on` ordena o início, sem garantir prontidão do backend.
É preciso aguardar migrações e API antes de consultar dados. Hosting, TLS, publicação de
imagens, alta disponibilidade e revisão operacional de produção permanecem fora do escopo.

**Rastreabilidade.** #36 é a referência comum dos épicos #11 e #13. A #32 foi encerrada por
duplicidade, conforme comentário remoto, e não recebe implementação paralela. #34 mantém
seu escopo de backend/banco e persistência; a validação coletiva por dois membros é #37.
A skill Docker recebe somente atualização de referências, mantendo estado `proposed`.
Resultados reproduzíveis desta entrega ficam em
[`estudos/verificacao-execucao-frontend.md`](estudos/verificacao-execucao-frontend.md).

---

## 8. Riscos técnicos

### Ambiente público observado em 09–10/11/2026

A configuração executada pelo PO usa frontend Next.js na Vercel, API Docker no
Render, PostgreSQL no Neon, envio pelo Resend e DNS no Registro.br. O
[registro de hospedagem](hospedagem.md) documenta escolha, alternativas discutidas,
configuração, responsabilidades, evidências e pendências das #169–#171, sem
promover os ADRs/RNFs ainda propostos. O Compose do ADR 08 continua sendo o
ambiente local; sua aprovação não representava decisão sobre hosting público.

As PRs #214/#215 acrescentam apresentação institucional e `departamento_nome`
opcional, obtido de `Unidade.nome` na origem SIGAA, preservando `departamento`
como código. A associação ORM é somente de leitura; não houve nova coluna ou
migração nessa correção. O frontend não acessa o Neon diretamente.

O [resultado manual SIGAA](estudos/importacao-neon-2026-11-10.md) comprova a carga
informada nesta sessão. Não comprova agendamento nem o worker contínuo de
descarte da moderação no ambiente hospedado. Esses processos precisam de
operação independente do servidor HTTP e de suas suspensões por inatividade.

### Riscos e mitigação

| Risco | Impacto | Mitigação |
|---|---|---|
| Páginas públicas do SIGAA em JSF, com ViewState e postback | Mudanças de fluxo podem interromper a coleta | POC HTTP e persistência validadas para CIC/2026.2; ampliar cobertura na #27 |
| Partida a frio: base vazia no lançamento | O produto não responde nada ao primeiro usuário | RF10 (estado vazio explícito) e ação de povoamento inicial junto ao time |
| Identificação indireta do avaliador em disciplinas com poucas avaliações | Risco de retaliação | RNF02 aprovado: mínimo de 3 avaliações para exibir critérios; abaixo disso, apenas contagem e dados insuficientes. O limiar reduz exposição, mas não garante anonimato |
| Estrutura do SIGAA muda sem aviso | Importação para de funcionar silenciosamente | RF19 (log de execução) e RNF07 (falha isolada) |
| Runtime Node no container do frontend | Ambiente mais pesado que hospedagem estática | Build standalone em múltiplas etapas; exportação estática exigiria reavaliar as rotas atuais (ADR 08) |


### Evolução #239 — publicação automática (14/11/2026)

Implementação da nova direção explicitamente autorizada pelo PO (RF20 atualizado).
Primeira transação confirma critérios e versão pendente. Sem manter locks no acesso
externo, filtro/API analisam; segunda transação bloqueia avaliação/versão e confere
estado e conteúdo antes de publicar. Um envio posterior ou retirada pode invalidar
a análise antiga. Falha da segunda etapa não desfaz os critérios já confirmados.
Decisões automáticas usam moderador_id nulo como ator sistema, mantendo retenção
vigente; não existe conta fictícia de moderador. Migração 20261114_01 permite essa
nulabilidade. Downgrade recusa-se a apagar auditoria automática ainda existente.


### Extensão local de comentários — #278

Fonte de comportamento: `docs/requisitos.md`, RF20 — Utilidade do comentário.
Mantidas as camadas e o ADR 01. `VotoComentario` representa a relação conta/versão
(N:N, um valor atômico dependente da chave inteira; sem contadores duplicados).
PK `(comentario_versao_id, usuario_id)` garante unicidade; CHECK restringe o voto;
FKs eliminam votos na exclusão física de versão/conta. O índice da PK atende resumos
por versão; índice de usuário atende sua exclusão sem varrer votos de todas as contas.
Repository concentra SQL/upsert/agregação; service aplica disponibilidade/autoria e
lock existente de avaliação → versão. Escrita não atualiza comentário/avaliação.
Descarte de texto manual, automático ou programado remove votos na mesma transação.
O endpoint de resumo tem sessão opcional e no-store: a lista pública permanece igual,
evita personalizar cache compartilhado e a UI consulta utilidade por versão no cliente.
Trade-off: uma consulta adicional por comentário exibido; sem tecnologia/dependência nova.
