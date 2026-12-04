# 📋 Engenharia de Requisitos — G7

## Recuperação isolada e roteiro de incidentes — #267

Fonte autorizada: escopo simplificado vigente da [#267](https://github.com/unb-mds/2026-02-UnDb/issues/267)
e solicitação de implementação de 17/11/2026. Exige roteiro curto com aviso privado,
acompanhamento de Nicolas, fatos mínimos e referência aos procedimentos existentes;
descrição factual do backup disponível; ensaio sintético em origem/destino novos e
distintos, com schema, revisão, vínculos e jornada pela aplicação restaurada.
Verificar sessão, autorização e retenção, reaplicando exclusões/revogações posteriores
ao backup antes de liberar a cópia. Registrar versão, resultados, limites e descarte.
Reutilizar o Bloco 7 da #266 como evidência parcial, sem presumir backup de produção.
Canal, acessos, janela real de backup e guarda do registro de exclusões precisam de
fonte operacional; ausências permanecem pendentes. Não cria política de guarda,
SLA, prazo legal, papel jurídico ou mecanismo de produção. Revisão jurídica formal
e estrutura empresarial ficam fora desta R2. Derivados: [roteiro](operacao/incidentes-recuperacao.md),
[manutenção](operacao/manutencao.md) e [transparência](transparencia.md).

## Registros de acesso — #266, Bloco 6

Fonte: decisão C do PO e EXECUTAR: BLOCO 6 e 7. Estado: implementado.
Mutações de autenticação, avaliação/comentário, denúncia, moderação, exclusão e
canal de titulares devem registrar UTC, operação, usuário autenticado quando
resolvido, IP de conexão, encaminhamento bruto não confiável, resultado e ID de
requisição. Sem corpo, senha, token ou texto de avaliação. Tabela privada, sem
endpoint/interface, retenção configurável de seis meses corridos e purga automática.
Premissa sobre Marco Civil e configurações externas permanecem pendentes de validação.

## Retenção e exclusão — #266, Bloco 5

Fonte: decisão B e EXECUTAR: BLOCO 5 do PO. Estado: implementado;
guarda mínima e operação em hospedagem permanecem pendentes de validação.
Exclusão de conta preserva identificador, e-mail, datas e estado de exclusão,
remove nome, senha, papéis, sessões e tokens e impede autenticação. E-mail fica
reservado: recadastro não reativa a conta e mantém resposta neutra. Base legal,
prazo e revisão dessa guarda permanecem pendentes de validação.
Avaliações e comentários excluídos são ocultados imediatamente e removidos
definitivamente após sete dias configuráveis, inclusive em cascata da conta.
Conteúdo rejeitado antes de publicar é apagado, mantendo metadados da decisão.
Denúncias encerradas permanecem até a purga do conteúdo, fora da fila/contagem
ativa. A purga automática também remove sessões/tokens/contadores expirados.
Restauração de backup deve reaplicar exclusões mediante registro mínimo de IDs
e datas; retenção e operação dos backups permanecem pendentes de validação.

## Restrição transversal — #266, Blocos 3 e 4

Fonte: decisão A e pedido EXECUTAR: BLOCO 3 e 4 do PO. Estado: implementado;
calibração e validações humanas permanecem pendentes de validação.
Avaliações e denúncias devem rejeitar excesso antes de escrita. Na falha do
limitador, avaliações seguem com alerta; denúncias usam teto local por processo.
Canal de titulares usa contadores compartilhados, continua desativado por padrão
e suspende acesso público na falha. Sem IP nas chaves. Contas usam ID interno;
anônimos compartilham capacidade global. Moderação/reconciliação usam limites por
papel; fila não tem bypass. Remoção urgente, retirada própria e atendimento pela
equipe mantêm autorização e registro de uso sem limitador. Operações administrativas
ausentes não são criadas por este escopo. Valores são PROVISÓRIOS, pendentes de
validação (item 4). O frontend apresenta 429/503 sem detalhes internos, informa
espera de Retry-After quando disponível, preserva preenchimento e anuncia erro
de forma acessível.

## Restrição transversal de autenticação — #266, Bloco 2

Fonte: decisões A e pedido `EXECUTAR: BLOCO 2` do PO nesta conversa. Estado de
entrega: **implementado**, com evidências na PR #280 e em
`docs/seguranca/limitador-auth-bloco-2.md`.

Cadastro, login, confirmação, reenvio de confirmação e recuperação/redefinição
devem limitar tentativas antes de efeitos. Restrições temporárias retornam 429
com Retry-After; indisponibilidade do limitador suspende esses fluxos com 503.
Cadastro, recuperação e reenvio não distinguem existência da conta nas respostas
e não enviam e-mail durante a restrição. Falha do provedor mantém resposta neutra.
Login tem atraso progressivo limitado e orçamento de até 100 tentativas entre
sucesso ou término da janela provisória, sem desativar permanentemente a conta;
sucesso reinicia o orçamento individual, preservando o global.
Confirmação/redefinição combinam orçamento do token com orçamento global contra
troca de tokens. Nenhum desses fluxos usa IP como chave ou bypass por papel.

Cadastro, reenvio e recuperação compartilham intervalo mínimo por destino e
orçamento diário de e-mail inferior à cota configurada do provedor. Reservas são
feitas também para destinos sem conta para não revelar existência; isso pode
consumir orçamento sem envio. Números são PROVISÓRIOS, pendentes de validação
(item 4). Logout e sessão válida mantêm o contrato, sem passar pelo limitador.
Reenvio solicita apenas e-mail institucional e retorno interno opcional; contas
confirmadas/inexistentes recebem a mesma resposta. Links anteriores não são
revogados por simples reenvio. RF02/RF24 e seus prazos vigentes são preservados.
## RF26 — Transparência, Termos e ciência no cadastro (#269)

**Validado pelo PO:** escopo consolidado da #269 em 16/11/2026 e solicitação
explícita nesta sessão em 17/11/2026 para executar toda a issue e informar o
caráter sem fins lucrativos. Esta autorização não redefine retenção ou moderação.

- **[RF26]** Disponibilizar `/privacidade` e `/termos-de-uso` publicamente, com
  versão/data, links no rodapé e no cadastro e linguagem acessível em celular/teclado.
- Declarar projeto acadêmico estudantil independente e sem fins lucrativos, sem
  vínculo oficial ou endosso institucional comprovado da UnB. Não converter isso em
  alegação de pessoa jurídica, certificação ou dispensa de proteção de dados.
- Consolidar inventário factual: dados, finalidade, origem, acesso, fornecedores e
  descarte vigente. Reaproveitar T01–T18 da PR #277 e correções da #279; registrar
  desconhecidos e atualizar votos #278 quando entregues.
- Explicar autoria não divulgada publicamente, vínculo interno com a conta, acesso
  restrito e identificação possível por texto/contexto; não prometer anonimato absoluto.
  Descrever serviços reais, envio condicional à IA, atendimento manual e limites de
  descarte/backups, sem inventar prazos, regiões, contratos ou práticas.
- Permitir crítica acadêmica negativa legítima; proibir ameaça, discriminação, ataque
  pessoal, exposição privada e contribuição deliberadamente falsa. Discordância docente
  não dá veto; votos não alteram notas ou moderação. Preservar RF20–RF22/RF25.
- Novo cadastro exige caixa inicialmente desmarcada de ciência dos Termos com link,
  versão vigente e confirmação explícita. Servidor rejeita ausência, falso ou versão
  inválida e registra versão e instante UTC junto à conta, sem aceitar data do cliente.
  Ciência não é consentimento genérico para tratamento de dados.
- Contas preexistentes permanecem com ciência desconhecida, sem preenchimento retroativo,
  bloqueio de login ou exigência de reaceite. Atualizações futuras não impõem reaceite nesta etapa.

Critérios: páginas acessíveis sem sessão; coerência com Home/Sobre; cadastro sem ciência
ou com versão inválida não cria conta/envia e-mail; cadastro válido persiste versão/data;
repetição não altera registro preexistente; login antigo preservado; links, teclado e
layout verificados em 320/768/1280 px. Inventário e limites em
[Transparência da R2](transparencia.md). Estado: **validado para R2; implementação e verificação locais concluídas; publicação pendente**.

## Restrição transversal de origens — #266

**Validada pelo solicitante em 16/11/2026 nesta conversa**, após apresentação da proposta
de CSRF no relatório da #266 e resposta explícita “Aprovar a proposta de CSRF”.

Operações mutáveis da API devem rejeitar origem explícita externa, nula ou inválida,
antes de autenticar/renovar sessão ou produzir efeitos. Somente origens exatas da lista
autorizada são aceitas. Sem origem explícita, conferir a origem da referência quando
presente; sem ambas, rejeitar login e operações com cookie de sessão. Demais clientes
sem cookie podem continuar usando as operações sem metadados de navegador, respeitando
autenticação/autorização específicas. Não aceitar automaticamente subdomínios, curingas
ou origens derivadas de cabeçalhos de proxy. Preservar o frontend autorizado e as consultas
GET conforme seus contratos. Rejeição retorna HTTP 403 sem refletir os cabeçalhos.

Esta decisão não define limites de abuso, nova duração de sessão, retenção ou permissão.
Origem não autentica clientes HTTP e o controle não impede XSS. Critérios: origens exatas
autorizadas passam ao fluxo normal; externas/null/malformadas/duplicadas são rejeitadas;
ausência de metadados com cookie/login é rejeitada; clientes sem cookie nas demais
operações e preflight legítimo permanecem compatíveis.

## RF25 — Contato, solicitações de titulares e política de moderação (#263)

**Validado pelo PO:** consolidação das issues #262, #263 e #264 autorizada por Nicolas
em 17/11/2026 para execução integral na Release 2, com base no contrato inicial de 15/11/2026.
Esta consolidação unifica canal de contato, atendimento aos titulares (LGPD) e política
de moderação sem criar novos prazos ou automações excessivas.

### 1. Canal de contato e atendimento (#263)
- Formulário e consulta públicos em `/contato`, acessíveis sem login estudantil, com links
  no rodapé e na página Sobre. Sete categorias válidas: `DADO_INCORRETO`, `COMENTARIO_ILICITO`,
  `NOTA_SUSPEITA`, `FRAUDE_COORDENADA`, `EXPOSICAO_PESSOAL`, `DIREITO_LGPD`, `OUTRA`.
- Protocolo aleatório em formato UUID e chave secreta alfanumérica de acompanhamento
  (32 bytes urlsafe). O banco persiste unicamente o hash SHA-256 da chave.
- O solicitante acompanha respostas da equipe e envia complementos ou pedidos de revisão
  usando o protocolo e a chave secreta. Não há envio de chaves ou respostas por e-mail, nem
  exibição pública de registros de outros solicitantes.
- Atendimento restrito às contas autorizadas: `CANAL_TITULARES_ATENDENTES` (Vinicius Gavaldao
  e Gabriel) registram triagem, providências e respostas; `CANAL_TITULARES_LEITORES` (Nicolas
  Zanin e Tiago Vieira) têm permissão de visualização restrita.
- Separação de visibilidade: eventos de triagem e providências são estritamente internos com
  identificação do responsável; eventos de resposta são visíveis ao solicitante e omitem a
  identidade do operador.
- Proteção contra abuso pelo limitador compartilhado no PostgreSQL da #266: contas usam ID
  interno e envios anônimos compartilham capacidade global, sem IP como chave. Na falha, o
  canal público é suspenso; excesso responde 429/Retry-After. Atendimento autenticado não
  passa pelo limitador. Ver configuração e limites em `docs/canal-titulares.md`.
- Recebimento de novas solicitações permanece desativado por padrão (`CANAL_TITULARES_ATIVO=False`),
  condicionado à retenção aprovada e à configuração explícita de operadores em produção.

### 2. Atendimento a pedidos de titulares (#262)
- Atendimento manual aos direitos dos titulares previstos na LGPD (confirmação, acesso,
  correção e avaliação de eliminação), registrado pelo canal de contato na categoria `DIREITO_LGPD`.
- Verificação proporcional de identidade: a equipe deve solicitar comprovação proporcional
  ao risco antes de divulgar dados privados ou executar mutações, vedada a exigência
  generalizada de documentos pessoais sensíveis ou cópias integrais de documentos.
- Distinção conceitual e técnica obrigatória entre três operações:
  1. **Retirada de comentário:** ação autenticada do próprio autor que oculta o texto
     da visualização pública, encerra denúncias abertas como `CONTEUDO_RETIRADO` e agenda o descarte
     do texto em 7 dias pela rotina vigente; as notas estruturadas dos 5 critérios permanecem
     ativas nos agregados estatísticos;
  2. **Desativação de acesso:** descrição operacional de bloqueio/revogação de credenciais;
     não há uma operação independente de desativação de conta implementada nesta entrega;
  3. **Exclusão de conta (#266, decisão B):** exclusão lógica transacional. Remove nome,
     senha, papéis, sessões, tokens e agradecimentos; preserva ID, e-mail reservado, datas
     de criação/exclusão e estado. Bloqueia login e não reativa por recadastro.
- Efeitos efetivos da exclusão lógica e FKs: avaliações e comentários ficam ocultos de imediato,
  deixam de compor agregados/consultas públicas e são purgados após sete dias configuráveis.
  `avaliacoes.usuario_id` é obrigatório e sem `ON DELETE CASCADE`, portanto a conta mínima
  preserva a referência durante a janela; não há desvinculação/anomização manual das notas.
  Na purga, avaliações, versões, denúncias, agradecimentos, decisões vinculadas e votos da
  versão são removidos transacionalmente; FKs são tratadas pela purga explícita (não por uma
  exclusão física direta da conta). Sessões e tokens são removidos na exclusão lógica.
  `votos_comentario.usuario_id` usa `ON DELETE CASCADE`, mas o serviço também remove votos
  feitos pela conta; votos de outras contas só saem quando a versão é purgada. FKs para
  `decisoes_moderacao.moderador_id` e `denuncias.denunciante_id` aceitam NULL;
  `decisoes_identidade.usuario_id` é obrigatório e reforça a preservação da conta
  mínima. `sessoes_usuario`, tokens e votos têm suas próprias FKs e remoção no ciclo descrito.
- Atendimento registra e encaminha pedidos; a allowlist de atendentes não concede autoria,
  moderação ou acesso administrativo ao banco. Retirada exige sessão do autor; remoção
  por violação exige moderador elegível no fluxo existente. Operações manuais sobre
  conta exigem verificação proporcional e executor técnico com acesso/autorização próprios,
  sem solicitar senha, cookie ou token de sessão do titular.
- Retirada de comentário permanece distinta: oculta o texto, encerra denúncias como
  `CONTEUDO_RETIRADO` e mantém a avaliação estruturada. Desativação de acesso não equivale
  à retirada nem à exclusão lógica, que oculta as avaliações/comentários da conta.
- Limites reais de backups: não foi criado backup de produção nem validada restauração real.
  A #266 ensaiou `pg_dump`/`pg_restore` com dados sintéticos em banco local; não comprovou
  rotina, retenção nem deleção seletiva em cópias hospedadas. Restauração/reaplicação de
  exclusões é procedimento operacional pendente de validação; não prometer apagamento
  instantâneo em backups.

### 3. Política de moderação e revisão de decisões (#264)
- Critérios objetivos de conteúdo proibido em comentários textuais: ofensas pessoais,
  xingamentos, palavrões, ameaças, discriminação de qualquer natureza, exposição de dados
  pessoais de estudantes/terceiros, spam e manifestações comprovadamente falsas.
- Exemplos claros distinguem crítica acadêmica legítima de infração:
  - *Crítica permitida:* avaliações sobre metodologia, ritmo de aula, disponibilidade de material,
    critérios de avaliação, clareza didática e exigência da disciplina (mesmo com tom severo
    ou desfavorável);
  - *Violação:* atribuição de adjetivos pejorativos à pessoa do docente, ataques à honra,
    ameaças, assédio, menção a dados de contato particulares ou declarações discriminatórias.
- Discordância do docente com a avaliação, notas desfavoráveis ou impopularidade de turmas
  não justificam remoção de comentário nem conferem poder de veto ao professor ou departamento.
- Fluxo real de moderação:
  - Triagem automática (quando habilitada) executa filtro local (léxico, homoglifos e substituições
    numéricas autorizadas) e API de moderação externa. Comentários sem nenhum sinal são
    publicados automaticamente;
  - Comentários com sinal, possível exposição de dados, falha de conexão, indisponibilidade ou
    exaustão de cota permanecem no estado `pendente` para revisão humana; não há rejeição
    automática pela IA;
  - Uma única ocorrência fundamentada independe de volume de denúncias para ser analisada por
    um moderador humano. O limiar de 50 contas autenticadas distintas com denúncia aberta é
    apenas um gatilho de suspensão preventiva automática do texto público, e não um requisito
    mínimo para análise manual.
- Revisão manual de decisão: solicitantes ou autores que discordem de uma decisão de moderação
  podem requerer revisão manual pelo canal de contato em `/contato`, enviando complemento com a
  fundamentação do pedido. A revisão é realizada por moderador elegível diferente do que tomou a
  decisão original, observados os impedimentos de autoria e denúncia. A revisão não
  recupera texto apagado nem cria transições: somente uma versão SUSPENSA pode usar
  RESTAURAR; REMOVIDO/REJEITADO não são restauráveis pelo fluxo existente. A resposta
  deve explicar a providência possível ou o limite encontrado, sem prometer reversão.
- Na retenção vigente, REJEITAR apaga o texto imediatamente e preserva metadados da
  decisão sem novo prazo geral definido. REMOVER/RETIRAR agendam purga da versão e
  dependentes após sete dias configuráveis. Outras decisões vencidas são descartadas
  pela rotina de moderação; não prometer eliminação de toda decisão em sete dias.
- Independência das avaliações e votos: a moderação de texto não altera as notas ou critérios
  estruturados da avaliação (RF14/RF15). Votos de utilidade de comentários (#278), já integrados
  em develop, destinam-se à relevância; não constituem denúncia, não acionam moderação e não
  interferem no cômputo das notas. Seguem o ciclo de descarte aprovado da versão, sem retenção
  adicional.

Especificação de requisitos do sistema de **Avaliação de Professores e Disciplinas da UnB**,
desenvolvido para a disciplina de Métodos de Desenvolvimento de Software (MDS) 2026/2.

> Este documento é a **fonte de verdade** dos requisitos. O `specs.md` é derivado dele.
> Mudanças de requisito são feitas aqui primeiro, e o `specs.md` regenerado em seguida.

**Estado:** requisitos funcionais e escopo do Release 1 validados com o time.
RNF02 validado pelo PO nesta revisão; os demais requisitos não-funcionais permanecem **propostos**.
RF20–RF22 detalhados a partir das decisões explícitas do solicitante na discussão da
Issue #154; origem, estado e evolução pendente estão registrados na seção 11.
Este detalhamento não afirma implementação ou homologação das funcionalidades da R2.

---

## 1. Objetivo

Dar a qualquer aluno da UnB acesso à informação sobre professores e disciplinas que hoje
circula apenas em redes sociais informais, permitindo decisão de matrícula fundamentada e
comparável, **independentemente de quantas pessoas ele conheça no curso**.

---

## 2. Origem dos requisitos — pesquisa com usuários

Nós percebemos a necessidade de tornar esse conhecimento acessível sem depender de contatos pessoais. Essa motivação guiou o desenvolvimento do produto.

### 2.1 Situação atual

O aluno tem três caminhos para saber como é um professor: perguntar no grupo geral da
faculdade, falar com um colega que já cursou, ou cursar uma semana e trancar a matrícula.

### 2.2 Problema identificado

A informação existe, mas **está presa numa rede social informal**. Quem tem veterano
conhecido resolve em uma conversa; quem não tem decide sem base ou paga o custo de uma
semana de semestre. O grupo geral, único canal aberto, exclui na prática três perfis:

- aluno de 2º e 3º semestre, que já escolhe matrícula mas ainda não formou rede;
- aluno introvertido, que não se expõe num grupo de centenas de pessoas;
- aluno de **módulo livre**, que cursa em outro departamento e não tem a quem perguntar.

O terceiro é o mais forte: é o caso em que o boca a boca não funciona em nenhuma hipótese.

### 2.3 Hipóteses não validadas

Registradas para não serem tratadas como fato: que didática e taxa de reprovação sejam os
fatores **decisivos** da escolha. Os alunos citaram ambos, mas o peso relativo não foi medido.

---

## 3. Personas

| Persona | Perfil | Dor principal | Papel no produto |
|---|---|---|---|
| **P1 — Aluno sem rede** | 2º/3º semestre, introvertido, ou cursando módulo livre | Decide o semestre inteiro sem informação | Consome |
| **P2 — Veterano que já se queimou** | 5º semestre em diante, com rede formada | A informação que circula é boato, não dado comparável | Alimenta |

A P2 é quem torna o produto viável: sem ela a base nasce vazia e a P1 não é atendida.

---

## 4. Perfis de usuários (atores)

| Perfil | Descrição | Permissões |
|---|---|---|
| **Visitante** | Usuário sem autenticação | Consultar professores, disciplinas e resultados agregados; na R2, ler comentários publicados e denunciá-los |
| **Estudante** | Usuário cadastrado e autenticado | Tudo do visitante; registrar avaliação/comentário exige e-mail confirmado; denunciar não exige confirmação |
| **Moderador** | Membro da equipe designado pelo PO, com conta autenticada e e-mail confirmado | Tudo do estudante + fila e ações de moderação da R2; não pode julgar seu próprio comentário ou denúncia |

---

## ⚙️ 5. Requisitos Funcionais (RF)

### Módulo 1 — Identificação e acesso

- **[RF01] Cadastro enxuto:** o sistema deve permitir cadastro solicitando apenas nome,
  e-mail com domínio `@aluno.unb.br` e senha. A conta é criada antes da confirmação do
  endereço, mas somente pode registrar avaliações depois da confirmação por link, conforme
  RF14. Não devem ser solicitados no cadastro matrícula, CPF ou histórico acadêmico. A
  importação opcional do histórico ocorre depois do cadastro, nos limites do RF28.
- **[RF02] Sessão autenticada:** o sistema deve autenticar o usuário e manter, no servidor,
  uma sessão identificada no navegador por cookie seguro. A sessão deve expirar após sete
  dias consecutivos de inatividade e ser invalidada no logout.
- **[RF03] Avaliação única com substituição:** o sistema deve manter apenas uma avaliação
  por usuário, professor e disciplina. Um novo envio válido para a mesma combinação
  substitui a avaliação anterior, sem criar registro adicional.
- **[RF04] Consulta sem cadastro:** o sistema deve permitir consulta livre a todos os
  resultados agregados sem exigir autenticação.

### Módulo 2 — Busca e navegação

- **[RF05] Busca por professor:** o sistema deve permitir pesquisar professor por nome,
  incluindo nome parcial.
- **[RF06] Busca por disciplina:** o sistema deve permitir pesquisar disciplina por nome ou
  por código.
- **[RF07] Busca entre departamentos:** a busca não deve filtrar por curso ou departamento
  do usuário. Uma disciplina de outro departamento deve ser encontrável e consultável
  normalmente (caso de uso módulo livre).

### Módulo 3 — Consulta de avaliações

- **[RF08] Exibição agregada:** o sistema deve exibir os cinco critérios de avaliação já
  consolidados para um professor em uma disciplina, e não a lista de avaliações individuais.
- **[RF09] Transparência estatística:** toda exibição de resultado agregado deve informar
  quantas avaliações o sustentam.
- **[RF10] Estado vazio explícito:** quando não houver avaliações, o sistema deve comunicar
  a ausência de dados de forma que não possa ser confundida com avaliação negativa.
- **[RF11] Estado conflitante:** para os critérios de natureza factual, quando não houver
  maioria clara entre as respostas, o sistema deve exibir estado "conflitante".

### Módulo 4 — Comparação

- **[RF12] Comparação entre professores:** o sistema deve exibir lado a lado os professores
  que oferecem a mesma disciplina, com seus critérios agregados.
- **[RF13] Ordenação:** a comparação deve ser ordenável pelo percentual de recomendação.

### Módulo 5 — Registro de avaliação

- **[RF14] Registro estruturado:** o sistema deve permitir que um estudante autenticado e
  com e-mail confirmado registre avaliação de um professor em uma disciplina através dos
  cinco critérios da seção 6, sem campo de texto livre na Release 1. Na Release 2,
  RF20 acrescenta comentário opcional, sem alterar as escalas ou a agregação dos critérios.
- **[RF15] Agregação por natureza do critério:** o sistema deve agregar cada critério
  conforme sua natureza, sem misturar regras de fato e de opinião (seção 6).

### Módulo 6 — Dados institucionais

- **[RF16] Importação de professores e disciplinas:** o sistema deve obter dados de
  professores, disciplinas e turmas a partir de páginas públicas do SIGAA.
- **[RF17] Cobertura de todas as unidades com turmas de graduação:** a importação deve
  consultar todas as opções de unidade da página pública de turmas do SIGAA e importar
  as que oferecem turmas de graduação, inclusive departamentos, institutos, faculdades
  e campi. Não se limita aos cursos de interesse imediato do time. Pré-requisito do RF07.
- **[RF19] Log de execução:** cada execução de importação deve registrar sucesso ou falha.

### Módulo 7 — Release 2

- **[RF18] Rotina de atualização:** o sistema deve atualizar os dados importados
  periodicamente.
- **[RF20] Comentários em texto livre:** permitir comentário opcional associado à
  avaliação única de estudante, professor e disciplina, com leitura pública sem autoria
  identificável e publicação condicionada à moderação vigente, conforme o detalhamento abaixo.
- **[RF21] Denúncia de conteúdo:** permitir que usuários autenticados, com ou sem e-mail
  confirmado, e visitantes denunciem comentários textuais por motivo obrigatório;
  distinguir as origens e suspender a versão ao atingir o limiar aprovado abaixo.
- **[RF22] Fila de moderação:** permitir que moderadores autorizados decidam sobre
  comentários pendentes, denunciados ou suspensos, preservando os critérios estruturados,
  com impedimentos, comunicação e registros privados conforme o detalhamento abaixo.

### RF20 — Regras de comentário

**Estado:** regras de produto aprovadas na discussão da #154; implementação posterior.
**Origem:** decisões R2-DEC-01 a R2-DEC-05 e R2-DEC-12 a R2-DEC-15, na seção 11.

1. O comentário é opcional e pertence à avaliação única do trio
   `(estudante, professor, disciplina)` de RF03, não a uma conversa avulsa da disciplina.
   Publicar, substituir ou retirar seu texto exige autenticação, e-mail confirmado e autoria
   sobre essa avaliação. Não se concede edição ou retirada de texto alheio a outro estudante.
2. Quando informado, o texto deve conter de **1 a 500 caracteres**, desconsiderando espaços
   no início e no fim. Texto vazio, só com espaços ou acima do limite é inválido. A ausência
   do comentário opcional não impede uma avaliação estruturada válida.
3. A associação ao estudante é interna. A consulta pública não expõe nome, e-mail,
   identificador de conta ou vínculo que identifique o autor. Comentários publicados podem
   ser lidos sem cadastro. Isso não autoriza exibir avaliações individuais nem critérios
   agregados abaixo do mínimo de RNF02; aprovação de texto não altera esse requisito.
4. **Triagem automática com revisão humana por exceção (#239, autorização do PO em 14/11/2026).**
   Com o fluxo habilitado, todo texto novo ou substituto passa pelo filtro local e pela
   API de moderação. Publicar automaticamente somente sem sinais em ambos. Sinais,
   possível exposição de dados, falhas, limite ou configuração incompleta mantêm o
   texto pendente; não há rejeição automática. A ausência de sinais não garante
   adequação. Sem habilitação, permanece a aprovação humana prévia. Edição não
   contorna suspensão, remoção ou denúncias abertas da versão anterior.
5. O moderador deve rejeitar ofensas pessoais, xingamentos, palavrões, ameaças,
   discriminação, exposição de dados pessoais de estudantes/terceiros e spam. Críticas
   acadêmicas negativas são permitidas; discordância do moderador não justifica rejeição.
6. Os cinco critérios válidos são registrados/substituídos normalmente enquanto o texto
   aguarda revisão ou é rejeitado. As ações sobre texto não removem notas, não alteram
   contagens de avaliações e não mudam as fórmulas de agregação.
7. Ao enviar novo texto, a versão anterior aprovada permanece pública até a aprovação do
   substituto, **desde que não esteja suspensa ou removida**. Suspensão não é contornada
   pelo envio de uma edição. Se o substituto for rejeitado, não substitui a versão anterior
   nem muda seu estado; seu próprio texto é descartado.
8. Reenviar somente os critérios, sem novo comentário, mantém o texto existente. A retirada
   exige ação explícita do autor e preserva os cinco critérios. Ela retira o texto público,
   cancela eventual substituto pendente e encerra denúncias abertas como `conteúdo retirado`,
   sem julgar sua procedência. Um moderador não pode restaurar texto retirado pelo autor.
9. Ao aprovar um substituto, a versão anterior é substituída e seu texto não é conservado.
   Suas denúncias abertas são encerradas como `versão substituída`, sem transferir motivos,
   contagem ou suspensão para o novo texto. Uma versão retirada/removida só pode voltar
   como um novo texto submetido à moderação, não por restauração da versão retirada.
10. O autor acompanha na aplicação o estado do próprio comentário, incluindo a distinção
    entre versão pública e substituto em revisão. Isso não dá acesso a identidades de
    denunciantes ou aos registros privados de moderação.

### RF20 — Utilidade do comentário (#278, R2 de 16/11/2026)

**Estado:** escopo autorizado pelo PO na #278 e na solicitação de implementação.

- Conta estudantil com e-mail confirmado pode marcar útil ou não útil na versão publicada
  de comentário de outra conta. Uma conta tem no máximo um voto por versão; repetir,
  trocar e retirar são operações idempotentes, com identidade validada no servidor.
- Visitantes e contas não confirmadas podem consultar contagens. Somente a própria conta
  recebe seu estado de voto; não há lista pública ou interna nova de votantes.
- Versão indisponível não aceita votos nem divulga contagens/estado. Substituto começa
  sem votos herdados. Suspensão conserva os votos junto da versão; restauração da mesma
  versão preserva-os. Rejeição/substituição descarta votos com o texto; retirada/remoção
  segue os sete dias existentes, apagando votos no descarte. Exclusão física da versão
  ou da conta elimina os respectivos votos. Não há arquivo ou histórico de votos.
- Essa aplicação do ciclo da versão aos votos não amplia retenção. Não foi localizada
  regra anterior específica de votos: registrar no PR como ponto a confirmar na #263.
- Votos não alteram ordenação, notas/agregados, denúncias, publicação ou moderação.
  Crítica impopular permanece sujeita às mesmas regras de qualquer comentário.
- Controles têm rótulos, foco visível preservado após o envio, teclado e estados de
  carregamento e erro, em desktop e celular. Falha não apresenta sucesso ou contagem inventada.

Critérios verificáveis: autorização (visitante/não confirmado/próprio autor), identidade
não fornecida pelo cliente, unicidade inclusive concorrente, repetição/troca/retirada,
privacidade por sessão, versões sem herança, indisponibilidade, descarte e isolamento de
notas/denúncias/estado/ordenação. Sem ranking, fraude ou serviço/dependência novos.

### RF21 — Regras de denúncia

**Estado:** regras de produto aprovadas na discussão da #154; implementação posterior.
**Origem:** R2-DEC-06 a R2-DEC-08 e R2-DEC-11 a R2-DEC-15, na seção 11.

1. A denúncia tem como alvo uma **versão do comentário textual**; os cinco critérios
   estruturados não são denunciáveis por esse fluxo. Usuários autenticados podem denunciar
   com ou sem confirmação de e-mail. Visitantes sem login também podem denunciar.
   Conforme decisão do PO na implementação coordenada das #160/#161, somente
   versões atualmente publicadas aceitam novas denúncias; versões suspensas não aceitam.
2. Cada denúncia exige um motivo da lista fechada correspondente à política de RF20:
   `ofensa pessoal`, `xingamento`, `palavrão`, `ameaça`, `discriminação`,
   `exposição de dados pessoais` ou `spam`. Não há justificativa textual livre.
3. Para autenticados, existe no máximo **uma denúncia em aberto por conta e versão**.
   A repetição não cria nova denúncia aberta nem aumenta a contagem. Visitantes podem
   repetir; suas denúncias são agrupadas por comentário/versão, sem garantia de uma pessoa
   diferente por registro. Não há deduplicação por navegador aprovada nesta etapa.
4. A fila distingue denúncias de contas autenticadas das feitas sem autenticação,
   apresentando separadamente seus registros/contagens para análise humana. A origem
   autenticada não classifica automaticamente uma denúncia como verdadeira, nem a origem
   anônima a classifica como abusiva. Registros de denúncia não são públicos.
5. O limiar inicial é **50 denúncias em aberto de contas autenticadas distintas sobre a
   mesma versão publicada**. Contas sem e-mail confirmado contam. Denúncias anônimas,
   duplicadas e encerradas não contam. Abaixo de 50, a denúncia por si só não suspende o
   texto; a atuação humana continua disponível conforme RF22.
6. Ao atingir o limiar, a versão fica `suspensa`, deixa de ser exibida publicamente e é
   encaminhada à revisão humana. Seu texto permanece disponível internamente para revisão.
   Esse evento não remove os cinco critérios nem representa decisão de procedência.
7. O registro válido retorna confirmação tanto ao autenticado quanto ao visitante. Não há
   painel ou protocolo de acompanhamento posterior da denúncia em tempo real nesta etapa.
   Ao decidir sobre a versão, RF22 encerra as denúncias relacionadas. Retirada e substituição
   seguem os motivos de encerramento específicos de RF20.
8. Na suspensão pelo limiar **ou na remoção humana de um comentário denunciado**, as contas
   com denúncia aberta relacionada recebem agradecimento na aplicação. A mensagem fica
   disponível até a primeira exibição e é apagada depois; não depende de o usuário estar
   conectado no momento da ação. Não revela autor ou outros denunciantes. Visitantes não
   recebem acompanhamento posterior. Retirada pelo autor e rejeição de outro texto não
   disparam agradecimento.

### RF22 — Regras de moderação

**Estado:** regras de produto aprovadas na discussão da #154; implementação posterior.
**Origem:** R2-DEC-04, R2-DEC-09 a R2-DEC-15, na seção 11.

1. O PO designa e remove a permissão de moderador entre membros da equipe com conta
   autenticada e e-mail confirmado. A fila e suas operações são restritas a essa permissão.
   Usuário comum, visitante ou conta sem a permissão não pode moderar.
2. A fila inclui textos novos/substitutos pendentes de aprovação e versões denunciadas ou
   suspensas. O moderador pode aprovar/rejeitar pendentes, manter/remover da exibição pública
   textos denunciados e restaurar/remover da exibição pública textos suspensos. A revisão humana inclui textos pendentes pela triagem, não apenas conteúdo denunciado.
3. O moderador não pode julgar seu próprio comentário nem um caso com denúncia sua. Outro
   moderador deve decidir; sem outro disponível, o caso permanece pendente e uma suspensão
   existente é preservada. A permissão de curadoria não elimina esse impedimento.
4. Manter/restaurar texto após análise de denúncias improcedentes encerra essas denúncias
   sem alterar os critérios. Remover encerra as denúncias relacionadas e impede a exibição
   do texto. A restauração se aplica à versão suspensa ainda disponível, não a versões
   retiradas pelo autor, substituídas ou já descartadas.
5. Apenas denúncias e decisões de moderação exigem registros de auditoria nesta etapa,
   com referência à versão, data/hora, ator interno quando existir, mudança de estado e
   motivo. Decisões exigem motivo registrado. Não se exige um histórico de auditoria separado
   para toda publicação, edição ou retirada; os estados e vínculos necessários aos fluxos
   ainda devem ser mantidos conforme as regras de retenção.
6. Esses registros são privados. Moderadores podem consultar textos necessários à análise,
   registros e nome/e-mail dos autores e denunciantes autenticados. Visitantes denunciantes
   não têm identidade cadastrada. Acesso interno não autoriza expor identidades ao público,
   ao autor do comentário ou a outros denunciantes.

### Estados, transições e retenção de RF20–RF22

Os nomes abaixo descrevem comportamentos de produto, sem impor enums, tabelas ou endpoints.
Uma versão em revisão pode coexistir com a versão publicada anterior; os estados são
atribuídos a cada versão, não compartilhados automaticamente entre versões.

| Origem | Evento/ator autorizado | Resultado e efeito |
|---|---|---|
| Sem texto / nova versão | Autor envia texto válido | `pendente`; sem publicação do novo texto |
| `pendente` | Triagem habilitada, sem sinais, versão ainda atual | `publicado`; ator sistema auditado; substitui versão anterior elegível |
| `pendente` | Moderador aprova | `publicado`; se substituto, encerra denúncias anteriores e descarta texto substituído |
| `pendente` | Moderador rejeita | `rejeitado`; texto rejeitado não é conservado; versão anterior mantém seu estado |
| `publicado` | Denúncia abaixo do limiar | Mantém estado; entra na fila com denúncias separadas por origem |
| `publicado` | 50 contas distintas com denúncia aberta da versão | `suspenso`; texto oculto publicamente e revisão humana |
| `publicado` denunciado | Moderador mantém | `publicado`; denúncias analisadas são encerradas |
| `suspenso` | Moderador restaura | `publicado`; denúncias analisadas são encerradas |
| `publicado` denunciado / `suspenso` | Moderador remove | `removido`; sem exibição pública; critérios preservados |
| Texto existente e eventual substituto pendente | Autor retira | `retirado`; cancela substituto e encerra denúncias sem julgamento |
| Versão anterior | Substituto aprovado | `substituído`; denúncias não passam para a nova versão |

Denúncias têm estado `em aberto` enquanto aguardam decisão sobre a versão. O encerramento
decorre de decisão humana, retirada pelo autor ou substituição aprovada, com o motivo
correspondente. **Encerrar não significa manter um registro arquivado da denúncia:** após
o encerramento ela não é conservada. O registro privado da decisão tem retenção própria.

| Informação | Retenção aprovada |
|---|---|
| Texto pendente, publicado ou suspenso | Disponível enquanto necessário ao estado vigente; suspensão conserva texto para revisão |
| Texto rejeitado | Não conservar após rejeição |
| Texto substituído | Não conservar após aprovação do substituto; manter anterior enquanto substituto ainda está pendente |
| Texto retirado pelo autor ou removido pelo moderador | Uma semana após retirada/remoção, apenas internamente; descartar ao final |
| Denúncia encerrada | Não conservar após encerramento |
| Registro de decisão de moderação | Uma semana após decisão, apenas internamente; descartar ao final |
| Agradecimento | Conservar até primeira exibição na aplicação e apagar depois, conforme esclarecimento da resposta 26 |

Uma semana corresponde a sete dias contados a partir do evento indicado. Descartar texto
inclui não conservar cópias desse texto nos registros de decisão; estes podem manter a
referência da versão e o motivo durante seu próprio prazo. Não há retenção permanente de
conteúdo ou denúncias encerradas aprovada por estas regras.

### Fluxos alternativos e condições de erro

| Situação | Comportamento exigido |
|---|---|
| Autor sem sessão ou sem e-mail confirmado | Não publicar/substituir/retirar texto; consulta pública continua disponível |
| Estudante tenta editar/retirar texto alheio | Negar a operação; não alterar texto ou critérios |
| Texto vazio/só espaços/acima de 500 caracteres | Informar invalidade do texto; não publicar esse texto nem impedir critérios independentemente válidos |
| Ausência de comentário no reenvio | Preservar texto existente, sem confundir ausência com retirada |
| Motivo ausente ou fora da lista de RF21 | Não registrar denúncia inválida; informar que é necessário um motivo permitido |
| Denúncia autenticada duplicada em aberto | Informar existência de denúncia aberta, sem duplicar registro/contagem |
| Conteúdo inexistente ou versão já retirada/substituída/descartada | Não aplicar denúncia/decisão à nova versão ou aos critérios; informar indisponibilidade do alvo |
| Conta sem permissão de moderação ou com impedimento | Negar decisão; manter estado do caso até atuação de outro moderador autorizado |
| Transição incompatível com estado corrente | Não executar a transição; informar estado inválido, sem restaurar texto descartado |
| Fila vazia | Informar ausência de itens pendentes, sem confundir com falha de consulta |

Mensagens e contratos técnicos devem distinguir esses casos; códigos HTTP, rotas e schema
serão definidos nas issues de implementação, não por este detalhamento documental.

### Critérios de aceitação de RF20–RF22

| ID | Cenário verificável | Origem |
|---|---|---|
| AC20-01 | Conta confirmada envia avaliação com texto de 1/500 caracteres; critérios são registrados e texto passa pela triagem vigente (publicado sem sinais ou pendente) | R2-DEC-01/02/04 |
| AC20-02 | Texto com 0/501 caracteres após desconsiderar espaços não é publicado; omitir comentário não impede avaliação válida | R2-DEC-01/02 |
| AC20-03 | Visitante lê somente texto publicado, sem nome/e-mail/identificador do autor ou valores individuais dos cinco critérios | R2-DEC-01/03; RF08/RNF02 |
| AC20-04 | Substituto aguarda nova revisão; anterior continua público se não suspenso/removido; rejeição não altera seu estado e descarta o substituto rejeitado | R2-DEC-04/05 |
| AC20-05 | Reenvio apenas de critérios mantém texto; retirada explícita cancela substituto e preserva critérios | R2-DEC-05/12 |
| AC20-06 | Crítica acadêmica negativa não é rejeitada por discordância; as categorias proibidas são avaliadas pela moderação humana vigente | R2-DEC-03/04 |
| AC21-01 | Visitante e conta com e-mail não confirmado denunciam com motivo permitido e recebem confirmação; motivo inválido não gera denúncia | R2-DEC-06/07 |
| AC21-02 | Mesma conta não cria segunda denúncia aberta da versão; relatos de visitantes podem repetir e são separados dos autenticados | R2-DEC-07 |
| AC21-03 | 49 contas distintas não suspendem por limiar; a 50ª suspende; relatos anônimos, duplicados ou encerrados não aumentam esse total | R2-DEC-08 |
| AC21-04 | Denúncia de versão substituída não é transferida; retirada/substituição encerra relatos sem julgá-los procedentes | R2-DEC-12 |
| AC21-05 | Suspensão pelo limiar ou remoção humana oferece agradecimento a denunciantes autenticados relacionados, inclusive no próximo acesso; primeira exibição apaga a mensagem | R2-DEC-11/15 |
| AC22-01 | PO concede/retira permissão; conta sem permissão não decide; moderador impedido não julga caso próprio | R2-DEC-09/10 |
| AC22-02 | Pendentes podem ser aprovados/rejeitados; denunciados mantidos/removidos; suspensos restaurados/removidos; nenhuma ação modifica os cinco critérios | R2-DEC-04/10 |
| AC22-03 | Sem moderador elegível, caso permanece pendente; texto retirado pelo autor não pode ser restaurado | R2-DEC-10/12 |
| AC22-04 | Fila separa origens; registros e identidades internas são inacessíveis publicamente; moderador autorizado consulta nome/e-mail de usuários envolvidos | R2-DEC-07/13 |
| AC22-05 | Decisão registra motivo, ator, versão, data/hora e transição; não arquiva denúncia encerrada nem copia texto rejeitado/substituído | R2-DEC-13/14 |
| AC22-06 | Ao completar sete dias, texto retirado/removido e registro de decisão não são conservados; pendente/suspenso permanece disponível para revisão | R2-DEC-14 |

Esses cenários orientam a verificação futura (#163). Sua presença não afirma que testes
funcionais foram implementados ou executados pela #154.

---

## 6. Critérios de avaliação — Release 1

| Critério | Formato | Natureza | Agregação |
|---|---|---|---|
| Didática | Nota de 1 a 5 | Opinião | Média |
| Dificuldade | Fácil / Médio / Difícil | Opinião | Moda |
| Chamada | Sim / Não | Fato | Maioria, com estado "conflitante" |
| Material | Não disponibiliza / Ruim / Médio / Bom | Fato + opinião | Maioria para disponibilidade + moda para qualidade |
| Recomenda a matéria | Sim / Não | Opinião | Percentual |

**Escala de didática.** Escolhido 1 a 5. Três níveis concentrariam quase todos os professores
no meio; mais de cinco produzem distinções que o avaliador não sustenta de forma estável.
É também a escala mais familiar ao usuário, o que reduz atrito num produto que depende de
volume de avaliações.

**Métrica de recomendação.** É a métrica-resumo. É a única que permite ordenar, já que os
cinco critérios usam escalas incompatíveis entre si. Também valida as demais: didática baixa
com alto percentual de recomendação indica fator não capturado — insumo para o Release 2.

---

## 🛡️ 7. Requisitos Não-Funcionais (RNF)

> **RNF02 validado pelo PO nesta revisão.** Os demais RNFs continuam propostos.

- **[RNF01] Privacidade do avaliador:** a avaliação não deve ser exibida publicamente de
  forma vinculada à identidade nominal de quem avaliou. O servidor não deve armazenar
  matrícula, CPF nem os demais dados pessoais do documento do histórico (nome, documento
  de identidade, data de nascimento). Dados acadêmicos, como disciplinas cursadas, IRA e
  menções, só podem ser armazenados no servidor para uma finalidade definida em requisito
  próprio, com consentimento específico e revogável; o RF28 é o primeiro caso.
- **[RNF02] Proteção contra identificação indireta:** quando um professor tiver poucas
  avaliações em uma disciplina, o resultado agregado pode permitir inferir quem avaliou.
  O sistema só deve exibir critérios agregados a partir de três avaliações por professor
  e disciplina. Abaixo disso, deve informar a quantidade e a insuficiência de dados, sem
  exibir valores dos critérios. O mínimo é uma escolha inicial de produto, não garantia
  empírica de anonimato, e pode ser revisto pelo PO.
- **[RNF03] Segurança de credenciais:** senhas devem ser armazenadas com hash forte;
  comunicação via HTTPS; consultas protegidas contra SQL Injection.
- **[RNF04] Reprodutibilidade em containers:** a aplicação deve subir via `docker compose up`
  sem comandos manuais no sistema do desenvolvedor.
- **[RNF05] Versionamento de schema:** toda alteração do esquema do banco deve ser feita
  por migração versionada e commitada. DDL manual não é permitido.
- **[RNF06] Arquitetura em camadas:** o backend deve separar routers/schemas, lógica de
  negócio, persistência e modelos, sem lógica de negócio dentro do router.
- **[RNF07] Resiliência da importação:** falha em uma fonte ou departamento não deve
  interromper a importação dos demais, e deve ser registrada (RF19).
- **[RNF08] Responsividade:** a interface deve ser utilizável em smartphone, já que a
  consulta acontece tipicamente durante o período de matrícula, fora do computador.

---

## 8. Restrições de produto

Restrições que valem para todo o sistema e não pertencem a um RF isolado.

- **Ordenação:** usar exclusivamente o percentual de recomendação. Não criar índice composto
  ponderando os cinco critérios — não existe fonte que justifique pesos entre eles.
- **Apresentação neutra:** Dificuldade e Chamada **não possuem direção boa ou ruim** e não
  devem receber codificação de valor (vermelho/verde, ícone de alerta, posição em ranking).
  "Difícil" é sinal de matéria séria para parte dos alunos; chamada é desejada por uns e
  evitada por outros. São critérios informativos.
- **Sem campo livre no Release 1:** nenhum campo de texto aberto, para que não exista
  conteúdo a moderar antes da infraestrutura de moderação existir.

---

## 🗺️ 9. Matriz de rastreabilidade por release

Registro histórico do planejamento da R1 e do início da R2, anterior às entregas
reunidas na [reconciliação da R2](releases/2.0.0-reconciliacao.md). Consulte também
as [notas da candidata 2.0.0-rc.1](releases/2.0.0-rc.1.md) para as entregas mais recentes
e as validações pendentes daquela candidata.

| Requisito | Descrição | Release | Estado |
|---|---|---|---|
| RF01–RF04 | Identificação, sessão, substituição sem duplicata, consulta anônima | R1 | Planejado — modelo de acesso validado; envio de e-mail ainda depende das decisões da seção 11 |
| RF05–RF07 | Busca por professor, disciplina e entre departamentos | R1 | Planejado |
| RF08–RF11 | Consulta agregada, transparência, estado vazio e conflitante | R1 | Planejado |
| RF12–RF13 | Comparação e ordenação | R1 | Planejado |
| RF14–RF15 | Registro de avaliação e regras de agregação | R1 | Planejado |
| RF16–RF17, RF19 | Importação manual do SIGAA, cobertura de graduação e log | R1 | Validado localmente; operação inicial manual |
| RF18 | Atualização periódica dos dados importados | R2 | Planejado; agendamento local ainda não configurado |
| RF20–RF22 | Comentários, denúncia e moderação | R2 | Regras detalhadas e aprovadas pelo solicitante na #154; implementação/homologação pendentes; filtro e IA não ativados |
| RNF02 | Mínimo de três avaliações para exibição detalhada | R1 | Validado pelo PO; implementação planejada |
| RNF01 | Privacidade do avaliador; texto revisado para o RF28 | R1 e R2 | **Revalidado pelo time na #308** (02/12/2026); implementação do RF28 pendente |
| RNF03–RNF08 | Segurança, containers, camadas, resiliência | R1 e R2 | **Proposto** |
| RF28, RF30, RF32, RF34 | Pendências de avaliação, semestre cursado, painel de cobertura e atalho para reportar dado incorreto | R3 | Validado pelo time em 02/12/2026; implementação planejada (#313 a #315, #319 a #328) |
| RF29, RF31, RF33 | Planejamento de IRA, lembrete de pendências e explorador de disciplinas | R4 | Validado pelo time em 02/12/2026; implementação planejada (#316 a #318, #329) |
| RF35–RF36 | Montador de grade e fluxograma do curso | Sem release | Validado pelo time em 02/12/2026; épicos (#330, #331), dependem de horários de turma e de base de currículos |

---

## 10. Métricas de sucesso

| Métrica | Definição |
|---|---|
| **Cobertura** | % de professores com pelo menos N avaliações |
| **Adoção** | Avaliações registradas por semestre |
| **Alcance** | Consultas realizadas por semestre |
| **Amplitude** | % de consultas a disciplinas fora do curso do próprio aluno |

Cobertura é a mais crítica: plataforma de avaliação sem massa de dados não responde nada.
N = 3, igual ao mínimo do RNF02 (decisão do PO em 02/12/2026, #309). Amplitude mede especificamente
se o caso de módulo livre (RF07) está sendo atendido.

---

## 11. Decisões de acesso e pendências

### Identificação, cadastro e sessão — validada para a Release 1

O grupo validou em reunião presencial de 09/09/2026, nas mesas do UAC, o seguinte modelo:

- a consulta de avaliações é pública e não exige conta;
- o registro de avaliações exige conta com e-mail confirmado;
- o cadastro solicita somente nome, e-mail `@aluno.unb.br` e senha;
- a posse do endereço é confirmada por link enviado ao e-mail cadastrado;
- somente quem mantém acesso ao domínio aceito pode concluir o cadastro; ex-alunos sem esse
  acesso e outros vínculos institucionais não são contemplados na Release 1;
- a sessão é mantida no servidor e identificada por valor aleatório em cookie `HttpOnly`,
  `SameSite=Lax` e `Secure` em produção;
- a sessão expira após sete dias consecutivos de inatividade; atividade válida renova esse
  prazo, e o logout invalida a sessão no servidor e remove o cookie do navegador;
- matrícula, CPF e histórico acadêmico não são coletados. *(Revalidado na #308 para o
  RF28: o cadastro continua sem esses dados; a importação opcional do histórico, depois
  do cadastro, segue o RNF01 e o RF28. Ver "Proposta RF28".)*

A reunião foi convocada no grupo de WhatsApp da equipe. Participaram Nicolas, Vinicius,
Gabriel, Tiago e Warlley; Yasmin não participou. A decisão vale para a Release 1 e será
reavaliada na validação geral da release, permitindo correções para a Release 2.

### Regras de produto — aprovadas pelo PO em 13/09/2026

Nicolas aprovou explicitamente, na conversa de revisão do repositório:

- Material: maioria para disponibilidade e moda para qualidade; não converter categorias em média numérica.
- Novo envio válido substitui a avaliação anterior para o mesmo usuário/professor/disciplina (RF03).
- Ordenação exclusivamente pelo percentual de recomendação.
- Mínimo inicial de três avaliações por professor/disciplina antes de exibir critérios (RNF02).

Na mesma conversa, Nicolas aprovou também os detalhes abaixo para #40/#51:

- Didática: média com uma casa decimal; recomendação: percentual inteiro. Em ambos,
  arredondamento de metades para cima (half-up).
- Dificuldade: moda; empate escolhe Difícil > Médio > Fácil.
- Chamada e disponibilidade de material: maioria simples; empate exato gera "conflitante".
- Qualidade de material: moda entre respostas que disponibilizam material; empate escolhe
  Bom > Médio > Ruim. Só é exibida se a disponibilidade agregada tiver maioria de "sim".
- Comparação por recomendação decrescente; empate usa quantidade de avaliações decrescente
  e, depois, nome em ordem alfabética. Resultados insuficientes ficam no final, sem percentual artificial.

Essas decisões não validam os demais RNFs nem alteram as pendências de execução e envio de e-mail.

### Contrato de cadastro — aprovado para a Issue #48 em 19/09/2026

- senha entre 8 e 128 caracteres, armazenada com Argon2id;
- confirmação por token opaco aleatório, de uso único, com validade de 24 horas; somente o
  hash do token é persistido;
- cadastro repetido retorna resposta genérica `202`, sem revelar se o e-mail já existe e
  sem alterar a conta existente;
- Resend é o provedor de produção, atrás de uma interface interna; na Release 1, o fluxo é
  exercitado exclusivamente pelo adaptador local sem envio externo;
- o formulário e a API aceitam somente nome, e-mail `@aluno.unb.br` e senha;
- a página de confirmação recebe o token e solicita a mutação por `POST` à API.

O domínio remetente do Resend é uma dependência operacional para envio a usuários reais,
planejada para a Release 2, e não uma mudança no domínio institucional aceito no cadastro.

### Decisões de comentários, denúncia e moderação — Issue #154

**Fonte de aprovação:** respostas humanas explícitas do solicitante aos blocos de perguntas
1–27 na sessão de esclarecimento da [Issue #154](https://github.com/unb-mds/2026-02-UnDb/issues/154),
vinculada à [Epic #145](https://github.com/unb-mds/2026-02-UnDb/issues/145). Os números
de resposta abaixo identificam a origem na conversa; não são comentários já publicados
no GitHub nem decisões atribuídas a outra pessoa nominalmente. As regras estão detalhadas
na seção 5, que permanece sua fonte canônica.

O diagnóstico de origem são AMB-002/003/004 da auditoria #149. Suas sugestões não constituem
aprovação: somente as alternativas expressamente escolhidas e os esclarecimentos do
solicitante foram incorporados. A resposta 7 substitui a exigência inicial de filtro
automático da resposta 4 pelo fluxo exclusivamente humano enquanto a lista não estiver
definida. A resposta 26 esclarece a retenção do agradecimento inicialmente indicada como
`não guarda` na resposta 25: conservar até a primeira exibição e apagar depois.

| Decisão | Estado | Regra aprovada / origem na sessão |
|---|---|---|
| R2-DEC-01 | Aprovada | Comentário opcional da avaliação única estudante/professor/disciplina; vínculo interno e autoria pública anônima (respostas 1–3) |
| R2-DEC-02 | Aprovada | 1–500 caracteres quando preenchido, desconsiderando espaços nas extremidades; critérios válidos independem do texto (8/11) |
| R2-DEC-03 | Aprovada | Leitura pública; política de conteúdo inclui ofensas, xingamentos, palavrões, ameaças, discriminação, dados pessoais e spam; crítica acadêmica negativa permitida (3/12) |
| R2-DEC-04 | Atualizada pelo PO em 14/11/2026 (#239) | Triagem automática quando habilitada; publicar somente sem sinais locais/IA. Sinais, falhas ou impedimentos seguem para revisão humana. Toda substituição passa pela triagem vigente. A regra exclusivamente humana anterior fica como histórico. |
| R2-DEC-05 | Aprovada | Anterior aprovado permanece durante revisão do substituto; rejeição não o substitui; autor pode retirar apenas texto (9/10) |
| R2-DEC-06 | Aprovada | Apenas texto é denunciável; conta autenticada confirmada ou não e visitante sem login podem denunciar (2/5/6) |
| R2-DEC-07 | Aprovada | Motivo fechado obrigatório sem justificativa livre; uma denúncia aberta por conta/versão; visitantes podem repetir, com separação de origens na fila (13/14) |
| R2-DEC-08 | Aprovada | Suspender com 50 contas autenticadas distintas com denúncia aberta da mesma versão; não contar anônimas/encerradas; contas não confirmadas contam (15/16) |
| R2-DEC-09 | Aprovada | PO concede/retira papel de moderador de membros da equipe com conta autenticada e confirmada (17) |
| R2-DEC-10 | Aprovada | Aprovar/rejeitar pendente, manter/remover denunciado, restaurar/remover suspenso; preservar critérios; impedimento de julgar comentário/denúncia próprios (18/19) |
| R2-DEC-11 | Aprovada | Autor acompanha próprio comentário; denunciante recebe confirmação sem acompanhamento em tempo real; agradecer a autenticados na suspensão ou remoção humana de denunciado (20/21) |
| R2-DEC-12 | Aprovada | Reenvio sem texto mantém comentário; retirada cancela substituto e encerra denúncias sem julgamento; substituição encerra denúncias antigas sem transferência (22) |
| R2-DEC-13 | Aprovada | Auditoria apenas de denúncias/decisões, privada; decisão registra motivo; moderador pode consultar nome/e-mail dos envolvidos autenticados (23/24) |
| R2-DEC-14 | Aprovada | Não conservar textos rejeitados/substituídos nem denúncias encerradas; textos retirados por autor/moderador e decisões por uma semana (25/27) |
| R2-DEC-15 | Aprovada | Agradecimento na aplicação disponível até primeira exibição; apagar depois (26) |

**Pendências e limites de evolução:**

| Item | Estado | Responsável / efeito |
|---|---|---|
| Lista de termos proibidos do filtro | Decisão pendente | Solicitante definirá depois; bloqueia ativação do filtro, não a moderação humana |
| Correspondência do filtro futuro | Aprovada, não ativada | Palavras/expressões completas, ignorando maiúsculas e acentos (resposta 7); sem promessa de detectar toda forma de disfarce |
| IA sem aprovação humana prévia | Autorizada pelo PO em 14/11/2026 na #239 | Publicação somente sem sinais do filtro e da API; demais casos pendentes; habilitação controlada e sem rejeição automática |
| Modelo de dados, rotas, códigos HTTP, concessão operacional do papel e descarte programado | Detalhamento técnico pendente | #156/#160/#161, conforme requisitos e governança; esta issue não aprova schema, biblioteca ou provedor |
| Reconhecimento de autoria de denúncia sem autenticação | Limitação do fluxo aprovado | Não há identidade de conta para visitantes; não prometer detecção automática de todo impedimento pessoal nem introduzir coleta de identidade por suposição. A proibição de julgar caso próprio permanece |
| Sugestão antiga de ocultação após 5 denúncias | Sugestão não adotada | Limiar aprovado é 50 contas autenticadas distintas; não aplicar o exemplo da #149 |
| Comentários avulsos, denúncia dos cinco critérios e arquivo permanente de denúncias | Fora do escopo aprovado | RF20 vincula à avaliação, RF21 restringe a texto e R2-DEC-14 determina descarte |

A aprovação destas regras específicas não promove RNF01 nem os demais RNFs propostos,
não aprova automaticamente ADRs, não altera as escalas/agregação e não comprova entrega
de aplicação. As issues dependentes #156/#159/#160/#161/#162/#163 devem consumir estas
decisões; mudanças substanciais de dados/arquitetura mantêm sua aprovação própria.

### Continuidade da busca no acesso — Issue #155

Na reavaliação de 27–28/10/2026, o solicitante autorizou nesta tarefa a ampliação restrita do destino
de retorno já entregue na #158: a rota interna de avaliação pode carregar também
tipo de busca, termo e ordenação. O contexto deve permanecer independente em cada
link de cadastro/confirmação, inclusive entre abas, sem guardar credenciais ou
respostas do formulário. Destinos antigos sem contexto continuam válidos.

O contrato aprovado permite somente `busca`, `q` e `ordem` na query de `return_to`,
com até 2.048 caracteres no destino completo e validação no frontend e no backend.
Não autoriza URLs externas, fragmentos, chaves extras/duplicadas, novas regras de
sessão ou preservação de rascunho. RF01/RF02/RF14 e as escalas permanecem vigentes.

### Demais decisões pendentes

O modelo de execução do banco foi definido durante a revisão do PR #55, em 11/09/2026:
SQLAlchemy síncrono, Alembic, PostgreSQL e driver `psycopg2`.

| Decisão | Bloqueia | Responsável |
|---|---|---|
| Estratégia de execução/deploy do frontend Next.js (servidor vs export estático) | Configuração definitiva de execução (#36); não bloqueia o scaffold local #29 | Time |
| ~~Valor de N da métrica de cobertura~~ Decidido em 02/12/2026 (#309): N = 3 | — | PO |
| Execução e operação da coleta em todas as unidades | RF17–RF19; escopo de graduação definido abaixo | Time |

### Escopo de cobertura definido na validação da Release 1

Em 24/09/2026, ficou definido que RF17 abrange todas as opções da página pública de
turmas do SIGAA que tenham ofertas no nível `GRADUAÇÃO`, inclusive institutos,
faculdades e campi. A enumeração deve considerar também opções sem ofertas no período,
para distinguir ausência de turmas de uma unidade não consultada. Outros níveis de
ensino ficaram fora desta decisão. A evidência de execução está em
[`estudos/validacao-release-1-sigaa-2026-09-24.md`](estudos/validacao-release-1-sigaa-2026-09-24.md).

Na preparação da Release 1, o PO definiu que a importação inicial pode ser executada
manualmente no ambiente local, inclusive na apresentação. A atualização periódica do
banco (RF18) passa para a Release 2. O comando de importação e seu registro de sucesso
ou falha (RF19) permanecem na Release 1; não é necessário instalar um agendamento
para lançar a versão 1.0.0.

### Nota — verificação de que o aluno cursou

O escopo original previa impedir avaliação de disciplina não cursada. O histórico de
matrícula por aluno não está disponível em página pública do SIGAA. Confirmada essa
limitação, a garantia do Release 1 passa a ser: identificação do avaliador (RF01–RF02) e
bloqueio de duplicata (RF03). Isso impede spam, mas não impede que alguém avalie professor
que nunca teve. **A limitação é assumida explicitamente**, não contornada por solução
não verificável.

### Nota — viabilidade do scraping

A [POC da #23](estudos/sigaa-poc.md), executada em 13/09/2026, demonstrou coleta HTTP de
108 ofertas do CIC em 2026.2, preservando sessão e controles JSF. Isso comprova o caso
demonstrado, não cobertura total, persistência ou atualização periódica. A integração
persistida é tratada na #25; cobertura e atualização periódica continuam nas #26/#27.

### Decisões da integração institucional — aprovadas em 17/09/2026

Para concluir a Issue #25, o time aprovou o seguinte contrato:

- toda oferta válida do SIGAA é representável, inclusive sem docente ou com múltiplos
  docentes;
- professor possui UUID interno e SIAPE quando a fonte o disponibilizar; sem identificador
  externo, cada ocorrência recebe identidade provisória, explicitamente não confirmada, e
  homônimos nunca são unidos automaticamente;
- turma e professor têm relação muitos-para-muitos. A identidade da turma é composta por
  fonte, unidade, período, componente e código textual da turma; docentes não fazem parte
  dessa identidade;
- unidade preserva o identificador público do SIGAA, o código interno e o nome exibido;
- disciplina preserva UUID interno, identificador público do componente e código acadêmico;
  conflitos entre essas identidades exigem reconciliação explícita;
- reimportação sincroniza o retrato da unidade/período: cria, atualiza e marca como inativas
  as turmas ausentes. Ausências só podem inativar registros quando a coleta completa foi
  validada; uma coleta parcial ou com erro nunca remove nem inativa dados anteriores;
- cada unidade é uma transação independente e cada oferta usa savepoint, de modo que uma
  falha não impeça as demais ofertas ou unidades;
- `sucesso=true` significa execução integral, sem erro nem divergência. O resultado
  estruturado é responsabilidade da #25; agendamento, histórico durável e monitoramento são
  responsabilidade da #26; cobertura de todas as unidades é responsabilidade da #27;
- a API nunca dispara coleta. A #25 entrega leitura institucional mínima; as Issues #44 e
  #45 permanecem responsáveis pela experiência de busca no frontend.

Consultas por nome são parciais, sem distinção de maiúsculas/minúsculas ou acentos. Busca
válida sem correspondência retorna lista vazia; recurso individual inexistente retorna 404;
homônimos são sempre apresentados separadamente.

---

## 12. Fora do escopo do Release 1

| Item | Motivo |
|---|---|
| Avaliação de personalidade do professor | Subjetivo demais e com risco de ataque pessoal |
| Comentários em texto livre e moderação | Release 2 |
| Atualização periódica automática dos dados do SIGAA (RF18) | Release 2; a Release 1 usa importação manual |
| Calouro como usuário primário | É matriculado automaticamente, sem escolha; torna-se usuário no 2º semestre |
| Verificação de que o aluno cursou a disciplina | Dado indisponível publicamente (ver seção 11) |

---

## 13. Rastreabilidade

- **[Documento de visão](visao.md):** síntese derivada do problema, público, valor, escopo,
  métricas e riscos do produto
- **[Auditoria de clareza e rastreabilidade (Issue #149)](estudos/auditoria-requisitos-issue-149.md):**
  auditoria de lacunas, termos vagos, estados pós-Release 1 e decisões pendentes de produto
- **[Issue #154](https://github.com/unb-mds/2026-02-UnDb/issues/154) / [Epic #145](https://github.com/unb-mds/2026-02-UnDb/issues/145):**
  detalhamento de RF20–RF22, com decisões humanas desta sessão registradas na seção 11
- **[Board de requisitos (Figma)](https://www.figma.com/board/qs0bvgeJXyfCxYFEDSX9VH/G7---Requisitos--Avalia%C3%A7%C3%A3o-de-Professores-UnB-):**
  pesquisa, personas, Double Diamond, priorização, story map e fluxos de usuário
- **Epic:** `[EPIC] Avaliações (Core do Produto)` (#14)
- **Sub-issues:** #38 a #43 e derivadas do story map
- **Governança:** `skills/governance/project-governance/` define quais decisões exigem
  aprovação humana explícita


## Evolução autorizada em 11/11/2026 — identidades docentes (#207)

Fonte: na conversa de revisão da #207, Nicolas autorizou a implementação da
associação institucional automática e do encaminhamento de dúvidas à moderação,
com reaproveitamento das decisões. A autorização inclui a permissão específica,
a preservação de dados e o bloqueio de colisões discutidos imediatamente antes.

- **[RF23] Identidades docentes entre importações — validado pelo PO nesta conversa:**
  o sistema deve reutilizar a identidade institucional do docente entre turmas,
  disciplinas, unidades e semestres quando os critérios institucionais conferirem.
  Dúvidas devem ficar disponíveis na área de moderação a pessoas com permissão
  específica, com evidências, prévia, confirmação de associação, decisão de manter
  separados ou permanência como pendente. Registrar responsável e justificativa,
  reaproveitando as decisões nas importações seguintes. Ser moderador de comentários
  não concede automaticamente essa permissão.
- A associação automática exige busca global completa, um único perfil com o nome
  completo normalizado e a disciplina/código/ID de componente no mesmo semestre.
  Nome por si só, lotação da unidade ou ano sem semestre não confirmam a identidade.
  Homônimos, fontes indisponíveis e dados divergentes continuam pendentes.
- Associação confirmada é distinta de migração de dados aplicada. Uniões de
  registros existentes exigem revalidação do grupo, sem perder IDs antigos,
  comentários ou avaliações. Colisão de RF03 bloqueia o grupo inteiro; não escolher,
  somar ou excluir avaliações. Preservar RNF02.
- A ausência em consultas atuais, especialmente de turmas antigas encerradas,
  não desfaz identidades nem avaliações históricas.

Critérios de aceite de RF23: reutilizar um UUID em novo semestre/unidade; preservar
as decisões de separação; negar acesso sem papel específico; rejeitar decisão de
uma versão obsoleta; apresentar prévia e histórico; bloquear colisões sem alterações
parciais; distinguir fonte indisponível de ausência de perfil. A implantação e o
lote real de reconciliação continuam sujeitos ao procedimento operacional da #207.

### Evolução de RF23 autorizada em 13/11/2026 — modelo híbrido

Fonte: Nicolas aprovou explicitamente usar o perfil institucional quando disponível,
aceitou o risco residual de homônimos sem perfil encontrado na mesma unidade e
solicitou implementar o híbrido, otimizar a consolidação e informar seu progresso.
Essa decisão substitui a proibição geral anterior somente no fallback abaixo.

- Priorizar associação institucional verificável. Quando a busca completa não
  encontra perfil ou o histórico não confirma a disciplina, reutilizar o cadastro por nome completo normalizado e unidade
  da oferta entre disciplinas, turmas e semestres. A associação deve permanecer
  identificável como provisória, sem afirmar confirmação institucional.
- Ampliação aprovada pelo PO após investigação das 41 ocorrências: múltiplos perfis
  e consultas inconclusivas podem receber associação local por revisão explícita.
  Em novas ocorrências, múltiplos perfis só reutilizam o conjunto exato de candidatos
  revisado; mudança exige nova revisão. Indisponibilidade reutiliza associação local
  existente. Identidades institucionais conflitantes continuam bloqueadas.
- Descobrir um perfil posteriormente deve permitir promover o cadastro preservando
  UUID e avaliações. União entre UUIDs distintos mantém a janela administrativa,
  prévia e proteção contra colisões de RF03. Manter os links antigos utilizáveis.
- Decisões humanas de manter separados não podem ser contornadas pelo fallback
  em outra turma/semestre do mesmo nome e unidade. O fallback não une unidades.
- Consolidar registros antigos deve apresentar progresso salvo por grupo e permitir
  retomar os restantes após interrupção; uma falha não pode deixar um grupo parcial.

Critérios complementares: repetir a importação sem novo cadastro na mesma chave
local; preservar o UUID ao promover para perfil; distinguir associação provisória
na fila; manter casos ambíguos na moderação; preservar avaliações e seus históricos;
retomar consolidação sem reaplicar grupos concluídos. Não foi aprovada uma meta de
segundos para produção: medições locais não são compromisso de duração remota.


## Evolução da moderação — Issue #239

Fonte: autorização explícita do PO em 14/11/2026: “é uma nova direção, pode implementar”.
Substitui a proposta anterior de IA apenas sob demanda. Todo comentário novo/editado
passa pela triagem quando habilitada, com publicação sem sinais e revisão humana
nos demais casos. Não rejeitar automaticamente; não alterar notas. Filtro, IA e
fluxo automático têm habilitação própria. A lista proposta continua revisável.
Decisões automáticas identificam o ator como sistema (sem atribuição a pessoa),
com versão, data, transição e identificação da integração/lista/modelo, sem copiar
texto. Mesma retenção de sete dias das decisões humanas. APIs devem informar ao
autor se o texto está publicado ou pendente; denúncia e retirada continuam disponíveis.

Critérios adicionais de aceite: publicação limpa inicial/editada; preservação de
versão anterior durante pendência; falha/limite sem perda dos critérios; bloqueio
local de dados; retirada concorrente sem republicação; não contornar casos
suspensos/denunciados; auditoria com ator sistema. [Guia](moderacao-ia.md).

### Evolução de RF20 — etapa inicial da #252, autorizada em 15/11/2026

Fonte: após consultar a [PR #258](https://github.com/unb-mds/2026-02-UnDb/pull/258) e o
[parecer de Gabriel](https://github.com/unb-mds/2026-02-UnDb/pull/258#pullrequestreview-5912949613),
o solicitante esclareceu nesta sessão que Gabriel tem a mesma autoridade de decisão de
Nicolas e lhe delegou os pontos sem decisão explícita. Em resposta às perguntas de escopo,
aprovou explicitamente a primeira etapa e seus critérios e autorizou implementar/validar
localmente com rótulos exploratórios, mantendo homologação e ativação pendentes.
A aprovação da PR anterior era exclusivamente documental; não é a fonte desta autorização funcional.

- Complementar a identificação de possíveis ofensas disfarçadas sem perder nenhum sinal
  ou categoria do filtro vigente. A detecção adicional é opcional e desativada por padrão;
  desativá-la deve restaurar o comportamento lexical anterior sem desligar filtro, IA ou triagem.
- Escopo aprovado: representações Unicode de compatibilidade, conjunto limitado de
  invisíveis/homoglifos da proposta e separadores/repetições dentro de termos conhecidos,
  com fronteiras de palavras, até três separadores e quatro repetições por posição.
- Substituições de letras por números, incluindo `m3rda`/`m4rda`, não pertencem a esta etapa.
  Não mudar lista, provedor/modelo nem enviar texto normalizado no payload externo.
- Trabalhar em cópia derivada para análise; preservar texto original, privacidade, permissões,
  retenção, substituições e critérios estruturados. Sinais/falhas mantêm revisão humana, sem
  rejeição automática; publicação sem sinais continua conforme a #239.
- Aceite local: preservar as detecções e categorias anteriores, incluindo U+FE0F/U+034F;
  detectar os casos das técnicas delimitadas e não acrescentar sinais nos controles negativos
  atuais. A meta de 90% do estudo não foi adotada como critério desta etapa incremental.
- Homologação humana dos rótulos, avaliação adicional e ativação em produção continuam pendentes.
  Esta autorização não permite habilitar a melhoria em produção ou usar comentários reais nos ensaios.

### Ampliação de RF20 — substituições numéricas da #252 (15/11/2026)

Fonte: solicitação explícita posterior do mesmo solicitante nesta sessão:
“inclua o tratamento para m3rda, p0rra e entre outros”. Essa autorização amplia a
primeira etapa; a exclusão de números acima descreve o escopo anterior.

- Detectar substituições numéricas por posição de termos conhecidos, incluindo `m3rda`
  e `p0rra`, sem transformar globalmente os números do comentário nem ampliar a lista.
- Usar correspondência delimitada por palavras/expressões, somando aos sinais já existentes.
  Resultado aproximado é sinal para revisão humana; não rejeitar automaticamente.
- A ampliação numérica tem habilitação própria, desligada por padrão e dependente do
  complemento já existente. Desligá-la restaura a primeira etapa sem desligar o filtro anterior.
- Números acadêmicos e identificadores maiores devem manter suas fronteiras. Limitação técnica
  a medir: um identificador isolado igual à grafia disfarçada pode ser sinalizado. Registrar os
  falsos positivos exploratórios, sem criar exceções semânticas ou declarar adequação definitiva.
  Isso não estabelece tolerância de falsos positivos homologada.
- Permanecem pendentes homologação dos rótulos e autorização de ativação em produção.
  Não foi autorizada a exceção `4→e` para `m4rda`, nem novo modelo/provedor ou envio de dados reais.

### RF24 — Recuperação de senha

**Estado:** validado pelo solicitante nesta conversa em 15/11/2026, ao aprovar
explicitamente o fluxo completo proposto de “Esqueci minha senha”.

- **[RF24] Recuperação de senha:** disponibilizar no acesso a solicitação de um link
  temporário no e-mail cadastrado e permitir definir uma nova senha por esse link.
- A resposta à solicitação não revela se o endereço tem conta.
- A recuperação mantém os limites de senha e a exigência de confirmação de e-mail
  vigentes; não cria conta nem confirma o e-mail automaticamente.

Detalhes de implementação para este fluxo: token aleatório separado da confirmação,
com apenas seu hash persistido, validade de uma hora e uso único. A troca é atômica,
invalida os demais links de recuperação e encerra as sessões anteriores. Uma falha
no envio não altera a senha nem invalida os links anteriores. Não há login automático.
O adaptador local continua mostrando o link nos logs; envio externo segue a configuração
operacional já existente, sem ativação de provedor nesta mudança.

### Revisão final — autorização do solicitante em 18/11/2026

Fonte: pedido nesta conversa para implementar reenvio de confirmação, revisar a home
(especialmente os destaques), melhorar a apresentação do catálogo de professores e
disciplinas e permitir consultar as próprias avaliações em “Minha conta”. Trabalho
na `develop`; PR e integração final aguardam a PR da Yasmin.

- **[RF27] Consulta das próprias avaliações — validado pelo pedido explícito:** a pessoa
  autenticada pode ver na própria conta as avaliações que enviou. As respostas individuais
  continuam privadas; essa consulta não libera acesso às avaliações individuais alheias.
- Reenvio mantém o contrato e as proteções já definidos na restrição de autenticação.
- A revisão visual mantém o catálogo, busca e critérios existentes. Os destaques atuais
  são por quantidade de avaliações; não há autorização para inventar contagens de visitas.

| Escopo | Origem | Estado na revisão de 18/11/2026 |
|---|---|---|
| RF27 | Solicitação explícita de 18/11/2026 | Implementação e validação local; integração pendente |
| Reenvio de confirmação | Restrição de autenticação e pedido de 18/11/2026 | Exposição do fluxo existente na interface |
| Home e catálogo | Pedido de 18/11/2026 | Revisão de apresentação; comportamento público preservado |

A implementação do RF27 foi integrada à `develop` pela [PR #286](https://github.com/unb-mds/2026-02-UnDb/pull/286)
e consta na [candidata 2.0.0-rc.1](releases/2.0.0-rc.1.md).

### Conferência de privacidade #265 — 20/11/2026

Fonte: escopo vigente da #265 e autorização explícita de Nicolas nesta conversa
para executar o trabalho pendente dentro da revisão geral. Preservar RF22, RF25,
RF26, RF27, mínimo de três e retenção vigente. Revalidar permissão de atendimento
ao retornar à aba e limpar dados privados após perda de sessão/permissão, sem
reexibi-los por uma resposta anterior. Isso aplica a autorização já existente,
sem criar novo papel, campo público ou prazo de guarda. Conferência hospedada
e aceite final continuam para #168. Matriz/evidências em
[privacidade das APIs](estudos/privacidade-apis-265-revisao-final.md).

### Proposta RF28 — Pendências de avaliação na conta (01/12/2026)

Fonte: pedido de Nicolas nesta conversa, em 01/12/2026, para transformar em requisito
as "pendências na conta", permitindo importar o histórico do SIGAA de forma totalmente
opcional, sem associar matrícula ou CPF, e guardar na conta a lista resultante.
Motivação já registrada: a P2 é quem alimenta a base (seção 3) e Cobertura é a métrica
mais crítica (seção 10). Referência observada: o TambureteiUnB (G9) importa o histórico,
mantém a lista do aluno no navegador e guarda no servidor só amostras sem `usuario_id`.
**Estado: validado pelo time na reunião de 02/12/2026, à tarde, por WhatsApp (presentes não informados).** Release 3 (decisão do PO em
02/12/2026, #309). Alterações do RNF01 e do RF01 aprovadas pelo time na #308. Pendências do
PO fechadas abaixo; ainda faltam as pendências técnicas e de texto listadas.

- **[RF28] Pendências de avaliação — validado:** a pessoa autenticada pode, por escolha
  própria, manter na conta uma lista de disciplinas que declara ter cursado, indicando
  opcionalmente o professor. A lista pode ser preenchida manualmente ou pela importação
  opcional do histórico do SIGAA. "Minha conta" lista como pendência cada item ainda sem
  avaliação da pessoa para aquele professor e disciplina (RF03), com acesso direto ao
  registro de avaliação (RF14) quando houver professor indicado. A pessoa pode remover um
  item ou a lista inteira e revogar o consentimento a qualquer momento. A lista é visível
  só para a própria pessoa e não entra em agregado, ordenação, destaque ou contagem pública.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC28-01 | Sem consentimento específico, separado do cadastro e dos termos gerais, nenhum item é gravado e "Minha conta" mantém só o RF27. Recusar não restringe nenhuma outra função | Pedido de 01/12; LGPD, consentimento |
| AC28-02 | Cada item gravado contém somente disciplina e, opcionalmente, professor. Não são gravados matrícula, CPF, IRA, MP, menção, frequência, situação, curso, semestre ou turma | Pedido de 01/12; RNF01 proposto |
| AC28-03 | Na importação, o documento do histórico e os dados fora do AC28-02 não são enviados ao servidor. Nome, documentos, CPF, data de nascimento e matrícula são descartados na leitura. Os demais dados acadêmicos (IRA, MP, menções, frequência, semestre, turma, situação, carga horária e pendências do currículo) não são gravados no servidor pelo RF28; podem ficar no próprio dispositivo, se a pessoa escolher, e ser apagados por ela a qualquer momento. No RF28, semestre, turma e situação servem só para a pré-seleção do AC28-09 e para desambiguar o professor | Minimização; pedido de 01/12 de preservar funcionalidades futuras para o próprio aluno |
| AC28-04 | Antes de gravar, a pessoa escolhe o que importar: marca ou desmarca cada item, marca ou desmarca grupos inteiros por situação e pode editar disciplina e professor de cada item. Só os itens marcados são gravados | Pedido de 01/12; minimização; correção pelo titular |
| AC28-05 | A pendência deixa de aparecer quando existe avaliação ativa da pessoa para o par e volta a aparecer se essa avaliação for excluída enquanto o item existir | RF03 |
| AC28-06 | Declarar ou importar não libera nem bloqueia avaliação e não é verificação de que a pessoa cursou | Seção 11, nota de verificação |
| AC28-07 | Moderação, atendimento e demais papéis não veem a lista de outra pessoa por nenhuma interface ou endpoint | RNF01 |
| AC28-08 | Remover um item, revogar o consentimento ou excluir a conta apaga os dados na hora, sem janela de sete dias (decisão do PO em 02/12/2026); o pedido de acesso do titular (RF25) a inclui | #266 Bloco 5; RF25 |
| AC28-09 | Pré-seleção proposta: aprovado, reprovado por média, por falta ou por média e falta e matriculado vêm marcados; trancado vem desmarcado; cancelado, dispensado, cumprido por aproveitamento, ENADE e componentes sem professor não são listados. Componentes em que a pessoa não foi aluna de turma, como monitoria, vêm desmarcados. Disciplina com mais de um professor gera um item por professor, cada um com sua própria marcação | Pedido de 01/12; histórico de exemplo |
| AC28-10 | Professor do documento sem correspondência única no catálogo, conforme as regras de identidade docente (RF23), vira item sem professor, que a pessoa pode completar. A importação não cria nem altera cadastro docente | RF23 |

#### Proposta de alteração do RNF01 e do RF01

O anonimato do produto é a não exposição pública de quem avaliou (primeira parte do
RNF01 e RNF02). A conta já guarda nome e e-mail institucional, portanto a lista do RF28
não aumenta a identificabilidade. A alteração trata de minimização: limitar o dado
guardado ao necessário para a finalidade.

| Item | Texto vigente | Texto proposto |
|---|---|---|
| RNF01, 2ª frase | O sistema não deve armazenar matrícula, CPF ou histórico acadêmico. | O servidor não deve armazenar matrícula, CPF nem os demais dados pessoais do documento do histórico (nome, documento de identidade, data de nascimento). Dados acadêmicos, como disciplinas cursadas, IRA e menções, só podem ser armazenados no servidor para uma finalidade definida em requisito próprio, com consentimento específico e revogável; o RF28 é o primeiro caso. |
| RF01, última frase | Não devem ser solicitados matrícula, CPF ou histórico acadêmico. | Não devem ser solicitados no cadastro matrícula, CPF ou histórico acadêmico. A importação opcional do histórico ocorre depois do cadastro, nos limites do RF28. |

Conflito a resolver: a decisão de acesso de 09/09/2026, validada pelo grupo, registra
que "matrícula, CPF e histórico acadêmico não são coletados". A própria decisão prevê
reavaliação na validação da release, com correções para a R2. A alteração acima foi
aprovada pelo time na #308 e aplicada ao RNF01 e ao RF01 (registro em
`docs/atas/2026-12-02-revalidacao-rnf01-rf01.md`). A revalidação desbloqueia o RF28 quanto
à privacidade; as demais pendências abaixo continuam.

Pendências do RF28:

| Pendência | Bloqueia | Quem decide |
|---|---|---|
| ~~Revalidação da decisão de 09/09 e aprovação das alterações do RNF01 e do RF01~~ Aprovado pelo time em 02/12/2026 (#308, ver ata) | — | Time/PO |
| ~~Remoção imediata ou pela janela de sete dias da #266~~ Decidido em 02/12/2026 (#309): remoção imediata | — | PO |
| ~~Pré-seleção por situação~~ Decidido em 02/12/2026 (#309): matriculado vem marcado e trancado desmarcado, como no AC28-09 | — | PO |
| Viabilidade de ler o histórico no dispositivo com variações de layout. Um exemplo real de 01/12/2026 tem camada de texto e traz, em cada linha, código, nome, professor(es), turma e situação, sem depender de turmas passadas na base. **Estudo #310 (02/12/2026):** leitura viável com PDF.js no dispositivo; IRA reproduzido em 4 históricos de 3 pessoas, professor presente no texto. Limite: todos da FCTE e com ingresso em 2025–2026 ([estudo](estudos/leitura-historico-pdf-issue-310.md)) | Importação (AC28-03, AC28-09) | Estudo técnico do time |
| ~~Release de destino~~ Decidido em 02/12/2026 (#309): Release 3 | — | PO |
| Texto do consentimento e menção na política de privacidade, termos (RF26) e [transparência](transparencia.md) | Publicação | Time |

Fora deste RF: fluxograma do curso, montagem de grade e verificação de autenticidade
do histórico junto ao SIGAA, que são propostas separadas. O rodapé do histórico indica
uma página pública de verificação que exige matrícula, data de emissão e código; usá-la
conflita com a minimização deste RF e precisa de decisão própria.

Expansão prevista, sem requisito ainda: funcionalidades para o próprio aluno a partir
do histórico, como acompanhamento e simulação de IRA. Elas podem usar os dados guardados
no dispositivo (AC28-03) ou, pelo RNF01 proposto, ser guardadas no servidor para acesso
em vários dispositivos, sem nova alteração do RNF01. Nesse caso, cada funcionalidade
precisa de requisito com finalidade definida e consentimento próprio, porque o
consentimento do RF28 cobre só as pendências de avaliação. Referência observada: o
NoFluxo UnB guarda no servidor, ligado ao usuário, o fluxograma extraído do histórico. Derivados a revisar após
validação: `specs.md` (regra sobre matrícula, CPF, IRA e histórico),
`docs/transparencia.md` e a restrição permanente equivalente no `CLAUDE.md`.

### Proposta RF29 — Planejamento de IRA no dispositivo do aluno (01/12/2026)

Fonte: pedido de Nicolas nesta conversa, em 01/12/2026, depois de o time considerar
interessantes as ideias de expansão. A proposta parte da ferramenta CalculaIRA, de
autoria do próprio Nicolas (https://nicolaszanin06.github.io/calcula_ira/), que importa o
histórico em PDF no navegador, calcula o IRA, simula menções e guarda os dados só no
navegador. **Estado: validado pelo time na reunião de 02/12/2026, à tarde, por WhatsApp (presentes não informados).**
Release 4 (decisão do PO em 02/12/2026, #309). Não depende da alteração do RNF01 proposta no RF28, porque nada é gravado no
servidor. Realiza a "Expansão prevista" do RF28.

- **[RF29] Planejamento de IRA — validado:** a pessoa pode, no próprio dispositivo,
  importar o histórico do SIGAA ou digitar suas disciplinas e ver o IRA atual, a evolução
  por semestre e o impacto de cada disciplina. Pode também simular menções nas disciplinas
  em andamento, ver o IRA projetado e calcular a média de menções necessária para uma meta
  de IRA. Mostra ainda as horas integralizadas por tipo de componente, para a pessoa
  comparar com o currículo no SIGAA. O cálculo segue a Resolução CEG nº 0001/2020: IRA é a soma de menção × créditos
  × peso do semestre dividida pela soma de créditos × peso do semestre, com peso igual ao
  menor valor entre o semestre cursado e 6 e menções SS = 5, MS = 4, MM = 3, MI = 2,
  II = 1 e SR = 0. Ficam fora do cálculo monitoria, CC, TR, TJ e disciplinas em andamento.
  O resultado é informativo e não tem valor oficial.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC29-01 | O documento do histórico, as disciplinas, as menções e os resultados não são enviados ao servidor. A leitura e o cálculo ocorrem no dispositivo e nenhuma requisição leva dados acadêmicos da pessoa | Minimização; RNF01 vigente; pedido de 01/12 |
| AC29-02 | Nome, documentos, CPF, data de nascimento e matrícula são descartados na leitura e não são mantidos nem exibidos | RNF01; AC28-03 |
| AC29-03 | Os dados ficam só no navegador, com apagar tudo e exportar/importar arquivo escolhidos pela pessoa. A página informa que limpar os dados do navegador apaga a lista | Pedido de 01/12; CalculaIRA |
| AC29-04 | Antes de salvar uma importação, a pessoa vê a lista extraída e pode marcar, desmarcar e editar cada item, como no AC28-04 | AC28-04; minimização |
| AC29-05 | A página mostra a fórmula e a fonte (Resolução CEG nº 0001/2020) e avisa que o resultado deve ser conferido com o histórico oficial | Resolução CEG nº 0001/2020 |
| AC29-06 | Simulação de menções e de meta nunca altera os dados salvos nem a integralização, e é identificada como simulação por texto, não só por cor | Pedido de 01/12; RNF08 |
| AC29-07 | IRA, menções e demais dados do histórico não entram em agregado, ordenação, destaque ou contagem de avaliações e não são cruzados com avaliações enviadas. Não há comparação com outras pessoas, ranking nem percentil | Restrições permanentes do produto; RNF01 |
| AC29-08 | Mobile e acessibilidade seguem o RNF08: sem rolagem horizontal em 320 px, uso por teclado, contraste e informação nunca só por cor | RNF08 |
| AC29-09 | Importar o histórico uma vez alimenta o RF28 e o RF29 sem pedir o arquivo de novo, sem gravar no servidor nada além do que o AC28-02 permite | RF28 |
| AC29-10 | A ferramenta exige conta autenticada (decisão do PO em 02/12/2026). O IRA vem junto do histórico, que a pessoa importa depois do cadastro. A conta só libera o acesso: nenhum dado acadêmico é enviado ao servidor | Decisão do PO de 02/12/2026; AC29-01 |
| AC29-11 | A integralização soma as horas cursadas com aprovação por tipo de componente, a partir do histórico importado, e é mostrada como conferência a ser comparada com o currículo no SIGAA. O sistema não afirma integralização nem formatura | Decisão do PO de 02/12/2026; AC36-03 |

Fora deste RF:

- guardar IRA, menções ou histórico no servidor. Exige requisito próprio, com finalidade
  definida e consentimento específico, conforme o RNF01 proposto no RF28;
- fluxograma do curso e montagem de grade, que são propostas separadas;
- verificação de autenticidade do histórico junto ao SIGAA (ver RF28).

Pendências do RF29:

| Pendência | Bloqueia | Quem decide |
|---|---|---|
| ~~Cabe no escopo do produto?~~ Decidido em 02/12/2026 (#309): sim. A disciplina e a Release 2 foram concluídas e o produto passa a ser do time, sem o limite de escopo da disciplina. A hipótese de que a ferramenta atrai e retém quem avalia segue sem evidência na pesquisa (seção 3) | — | PO |
| ~~Conferir a fórmula, a definição de créditos e a lista de componentes excluídos diretamente na Resolução CEG nº 0001/2020~~ Conferido no estudo #311 (02/12/2026): fórmula, menções e teto 6 corretos; créditos = CH ÷ 15, contagem do semestre e exclusão da monitoria são convenções, não texto da resolução. Ajuste do texto do RF29 proposto no [estudo](estudos/formula-ira-resolucao-ceg-issue-311.md), aguardando validação | AC29-05 | Time valida a proposta |
| ~~Integralização do curso~~ Decidido em 02/12/2026 (#309): entra na primeira entrega, calculada a partir do histórico (AC29-11). Confirmado no estudo #310: o histórico traz as horas exigidas e integralizadas por tipo de componente | AC29-11 | PO; estudo técnico do time |
| ~~Exige conta ou é público?~~ Decidido em 02/12/2026 (#309): exige conta (AC29-10) | — | PO |
| Reaproveitamento do código e do leitor de PDF do CalculaIRA: licença, integração ao frontend Next.js e compartilhamento com o RF28 | Implementação | Time |
| ~~Release de destino~~ Decidido em 02/12/2026 (#309): Release 4 | — | PO |
| Menção na política de privacidade, termos (RF26) e [transparência](transparencia.md), explicando que nada é enviado ao servidor | Publicação | Time |

Derivados a revisar após validação: `specs.md` (nova seção para o RF29),
`docs/transparencia.md` e a matriz de rastreabilidade.

### Proposta RF30 — Semestre cursado e evolução da recomendação (02/12/2026)

Fonte: feedback recebido pelo grupo em 02/12/2026, que sugeriu mostrar o semestre da
avaliação e um gráfico do desempenho do professor ao longo dos semestres. Nicolas definiu
que a medida do gráfico é o percentual de recomendação, a métrica-resumo da seção 6,
e não uma nota composta. Do mesmo feedback, foto do professor e materiais de estudo foram
descartados: a foto traz risco de imagem e de dados pessoais, e hospedar materiais
envolve armazenamento e direitos autorais fora do escopo; o critério "Material" da
avaliação já cobre a informação útil. **Estado: validado pelo time na reunião de 02/12/2026, à tarde, por WhatsApp (presentes não informados).**
Release 3 (decisão do PO em 02/12/2026, #309). Altera o RF14 e o RF03 (campo novo
na avaliação).

- **[RF30] Semestre cursado e evolução da recomendação — validado:** o registro de
  avaliação (RF14) passa a pedir o semestre em que a pessoa cursou a disciplina com o
  professor. A página do professor mostra a evolução do percentual de recomendação ao
  longo dos semestres. Cada ponto usa só as avaliações daquele semestre e só aparece
  com o mínimo de avaliações do RNF02. O gráfico não cria nota geral nem índice composto.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC30-01 | O registro de avaliação aceita o semestre cursado, opcional (decisão do PO em 02/12/2026), no formato AAAA.N (N = 1 ou 2). O servidor rejeita formato inválido e semestre posterior ao corrente | Feedback de 02/12; validação no servidor |
| AC30-02 | As opções oferecidas são os semestres em que há turma do professor naquela disciplina na base importada. Sem turma correspondente, a avaliação segue sem semestre | RF23; dados de turmas já importados |
| AC30-03 | A avaliação tem um único semestre. Ao substituí-la (RF03), a pessoa pode alterar o semestre. O semestre não cria uma segunda avaliação para o mesmo par | RF03 |
| AC30-04 | Avaliação sem semestre continua valendo nos agregados gerais e fica fora do gráfico. Avaliações anteriores à mudança ficam sem semestre, e a pessoa pode complementá-lo pela edição (RF27) | Compatibilidade; RF27 |
| AC30-05 | O gráfico mostra, por semestre, o percentual de recomendação inteiro, calculado como no RF13, por professor e disciplina (decisão do PO em 02/12/2026). Semestre abaixo do mínimo do RNF02 aparece como "dados insuficientes", sem valor | RF13; RNF02 |
| AC30-06 | O gráfico usa uma única medida, a recomendação. Não combina critérios, não usa cor de alerta nem ícone de positivo ou negativo, e o semestre não gera ranking. A ordenação do RF13 continua pelo percentual geral | Restrições permanentes do produto |
| AC30-07 | A mesma informação do gráfico está disponível em tabela de texto por semestre. Sem rolagem horizontal em 320 px, uso por teclado, contraste e informação nunca só por cor | RNF08 |
| AC30-08 | O semestre aparece só em agregados. Nenhuma interface ou endpoint expõe o semestre junto a uma avaliação individual ou à identidade de quem avaliou. O semestre no texto do comentário (RF20, Release 2) exige decisão própria por risco de reidentificação em turmas pequenas | RNF01; RNF02; RF20 |

Pendências do RF30:

| Pendência | Bloqueia | Quem decide |
|---|---|---|
| ~~Semestre obrigatório ou opcional~~ Decidido em 02/12/2026 (#309): opcional | — | PO |
| ~~Recorte do gráfico~~ Decidido em 02/12/2026 (#309): por professor e disciplina | — | PO |
| ~~Poucas avaliações por semestre~~ Decidido em 02/12/2026 (#309): sem agrupar por ano; semestre abaixo do mínimo mostra só "dados insuficientes" | — | PO |
| Pré-preencher o semestre a partir do histórico guardado no dispositivo (RF28, RF29), com confirmação da pessoa. Exigiria ajustar o AC28-03, que hoje limita o uso do semestre à pré-seleção da importação | Integração com RF28 e RF29 | Time/PO |
| Mudança de schema (coluna nula na avaliação, migração Alembic) e atualização do `specs.md` e da regra de agregação em `app/domain/` | Implementação | Time |
| ~~Release de destino~~ Decidido em 02/12/2026 (#309): Release 3 | — | PO |

Derivados a revisar após validação: `specs.md` (modelo de dados e regras de agregação),
`docs/arquitetura.md` (modelo de dados) e a matriz de rastreabilidade.

### Propostas RF31 a RF36 — Ideias de expansão (02/12/2026)

Fonte: rodada de ideias de Nicolas com o grupo nesta conversa, em 01 e 02/12/2026. As
seis propostas abaixo registram o que foi levantado para o time priorizar. A priorização abaixo é decisão do PO
em 02/12/2026 (#309), e o time validou as propostas na reunião de 02/12/2026, à tarde, por
WhatsApp (presentes não informados). Todas respeitam as restrições permanentes do produto: sem nota geral, sem
codificação de valor em dificuldade e chamada, sem valor abaixo do mínimo do RNF02 e sem
dados do histórico acadêmico no servidor fora de requisito próprio. **Estado: validado pelo
time, com a release da tabela abaixo.**

| RF | Ideia | Depende de | Porte estimado | Release |
|---|---|---|---|---|
| RF31 | Lembrete opcional de avaliações pendentes | RF28 (lista no servidor) | Pequeno | R4 |
| RF32 | Painel público de cobertura | N = 3 (seção 10) | Pequeno | R3 |
| RF33 | Explorador de disciplinas por unidade | RF08, RF13 | Pequeno | R4 |
| RF34 | Atalho para reportar dado incorreto | RF25 (`/contato`) | Pequeno | R3 |
| RF35 | Montador de grade | Horários de turma na base e decisão sobre o scraping do SIGAA | Grande (épico) | Sem release |
| RF36 | Fluxograma do curso | Base de currículos | Grande (épico) | Sem release |

Ordem de prioridade decidida pelo PO em 02/12/2026 (#309), cobertura primeiro. R3:
RF34, RF32, RF30 e RF28, nessa ordem. R4: RF31, RF33 e RF29. RF35 e RF36 ficam sem
release até a decisão sobre horários de turma e base de currículos.

#### Proposta RF31 — Lembrete de avaliações pendentes

- **[RF31] Lembrete de avaliações pendentes — validado:** a pessoa que mantém a lista do
  RF28 pode ativar, por escolha própria, um lembrete por e-mail para avaliar as disciplinas
  pendentes. O lembrete existe para aumentar a cobertura, mas nunca condiciona o uso do site.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC31-01 | O lembrete é desativado por padrão e exige consentimento específico, separado do RF28 e do cadastro | LGPD, consentimento |
| AC31-02 | Todo e-mail tem cancelamento em um clique, sem login, e a pessoa pode desativar também na conta | LGPD, revogação |
| AC31-03 | O e-mail traz só a quantidade de pendências e o link para "Minha conta". Não traz nome de disciplina nem de professor | Minimização; RNF01 |
| AC31-04 | No máximo um lembrete por semestre (decisão do PO em 02/12/2026), perto do fim do semestre, e não há envio quando a quantidade de pendências é zero | Evitar abuso |
| AC31-05 | Excluir a conta ou revogar o consentimento do RF28 encerra os lembretes | RF28; #266 Bloco 5 |

Pendências: ~~frequência máxima~~ decidida em 02/12/2026 (#309): no máximo um por semestre.
Faltam provedor de envio, limites de custo e texto do consentimento (Time/PO).

#### Proposta RF32 — Painel público de cobertura

- **[RF32] Painel de cobertura — validado:** página pública que mostra o avanço da base:
  quantidade e percentual de professores e disciplinas com o mínimo de avaliações, por
  unidade e no total. Serve de transparência e de incentivo à contribuição.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC32-01 | O painel mostra somente agregados da base inteira ou de uma unidade, sem valores de critérios de nenhum professor | RNF02 |
| AC32-02 | Unidades e professores não são ordenados nem destacados por cobertura, e não há ranking. A ordem é alfabética | Restrições permanentes do produto |
| AC32-03 | O percentual segue a definição de cobertura da seção 10, com N = 3 (decisão do PO em 02/12/2026), e a página informa a data da última atualização | Seção 10 |
| AC32-05 | O painel não mostra a contagem de professores ou disciplinas abaixo do mínimo do RNF02, só os que atingiram N. Evita inferir avaliadores em unidades pequenas | RNF02; decisão do PO em 02/12/2026 |
| AC32-04 | Mobile e acessibilidade seguem o RNF08, com tabela de texto equivalente a qualquer gráfico | RNF08 |

Pendências: ~~valor de N~~ e ~~contagem abaixo do mínimo~~ decididos em 02/12/2026 (#309):
N = 3 e a contagem abaixo do mínimo não aparece (AC32-05). Nenhuma pendência de decisão.

#### Proposta RF33 — Explorador de disciplinas por unidade

- **[RF33] Explorador de disciplinas — validado:** a pessoa navega pelas disciplinas de
  uma unidade ou por busca de palavra, para descobrir optativas e módulo livre, vendo o
  percentual de recomendação quando existir.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC33-01 | Filtros por unidade e por texto, usando os nomes institucionais e os códigos já preservados no catálogo | RF08; catálogo |
| AC33-02 | A única ordenação por desempenho é o percentual de recomendação decrescente do RF13, com a regra de empate existente. A ordem padrão é alfabética | RF13 |
| AC33-03 | Disciplinas abaixo do mínimo do RNF02 aparecem sem valor e sem selo | RNF02 |
| AC33-04 | Não há rótulos como "fácil" ou "difícil", nem cor de alerta em dificuldade ou chamada | Restrições permanentes do produto |

Pendências: a classificação de optativa e módulo livre depende do currículo (RF36), então
a primeira versão filtra só por unidade (PO).

#### Proposta RF34 — Atalho para reportar dado incorreto

- **[RF34] Reportar dado incorreto — validado:** páginas de professor, disciplina e turma
  ganham um atalho que abre o `/contato` (RF25) já com a categoria `DADO_INCORRETO` e a
  referência da página. Aproveita o canal existente, sem fila ou papel novo.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC34-01 | O atalho abre o formulário do RF25 com a categoria `DADO_INCORRETO` e o identificador da entidade e da página já preenchidos, editáveis pela pessoa | RF25 |
| AC34-02 | Não exige login estudantil e mantém protocolo e chave de acompanhamento do RF25 | RF25 |
| AC34-03 | O envio não altera nenhum dado automaticamente. A correção é decisão da equipe, e a de identidade docente segue o RF23 | RF23; RF25 |
| AC34-04 | Nada além do que o formulário do RF25 já recebe é coletado do reportante | RNF01; RF25 |

Pendências: nenhuma de decisão. Falta só o texto do atalho e o ponto exato em cada página (Time).

#### Proposta RF35 — Montador de grade (épico)

- **[RF35] Montador de grade — validado:** a pessoa seleciona turmas do semestre ativo,
  vê conflitos de horário e consulta, para cada disciplina, o percentual de recomendação
  dos professores. A montagem ocorre no dispositivo e nada da grade é enviado ao servidor.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC35-01 | A grade e as escolhas ficam só no dispositivo, com apagar e exportar pela pessoa | Minimização; RF29 |
| AC35-02 | O sistema detecta e mostra conflitos de horário entre as turmas escolhidas | Pedido de ideias |
| AC35-03 | Ao lado de cada turma aparece o percentual de recomendação do professor, com as regras do RF13 e do RNF02. O sistema não sugere "a melhor grade" nem ordena por desempenho | Restrições permanentes do produto |
| AC35-04 | A grade mostra a data da última atualização dos horários e avisa que o SIGAA é a fonte oficial | Dados do SIGAA |

Pendências: o modelo de turma hoje não guarda horário nem vagas, então depende da decisão
sobre a viabilidade do scraping do SIGAA e da atualização periódica (seção 11, #26 e #27);
avaliar integrar ou apontar para o SuaGradeUnB (`unb-mds/SuaGradeUnB`, referência do
projeto) em vez de reconstruir (PO/Time). Tratar como épico, sem prioridade antes do RF28.
Estudo #312 (02/12/2026): horário, vagas e local estão na mesma tabela pública de turmas já
raspada e são coletáveis. Diretrizes do PO na mesma data: o montador é feito no próprio
site, com implementação própria, e não mostra vagas; a
pessoa monta a grade olhando disciplinas, turmas, horários e professores. Basta coletar o
horário ([estudo](estudos/horarios-vagas-turmas-issue-312.md)). Release ainda a definir (PO).

#### Proposta RF36 — Fluxograma do curso (épico)

- **[RF36] Fluxograma do curso — validado:** a pessoa vê o fluxograma do seu curso com
  as disciplinas já cursadas marcadas, a partir do histórico lido no dispositivo, e acessa
  a página de cada disciplina no UnDb. O cruzamento ocorre no dispositivo.

| ID | Critério de aceitação proposto | Fonte |
|---|---|---|
| AC36-01 | O histórico é lido e cruzado com o fluxograma só no dispositivo, nos limites do AC28-03 e do AC29-01 | RF28; RF29 |
| AC36-02 | O fluxograma mostra pré-requisitos e permite abrir a página da disciplina no UnDb | Pedido de ideias |
| AC36-03 | O sistema não afirma integralização nem formatura. A página avisa que o resultado deve ser conferido com o histórico e o currículo oficiais | Resolução CEG nº 0001/2020; RF29 |
| AC36-04 | A primeira versão cobre um curso piloto, e cada curso novo exige a base de currículo correspondente | Escopo incremental |

Pendências: fonte dos currículos (estruturas curriculares públicas do SIGAA ou cadastro
manual por curso), escolha do curso piloto e responsável por manter os currículos (PO/Time).
Referência observada: o NoFluxo UnB guarda no servidor, por usuário, o fluxograma
extraído do histórico; aqui a proposta é fazer no dispositivo.

Derivados a revisar após validação de cada proposta: `specs.md`, `docs/transparencia.md`
e a matriz de rastreabilidade.
