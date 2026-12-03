# Horários e vagas de turma no SIGAA — #312

**Data:** 02/12/2026
**Alimenta:** RF35 (montador de grade, épico sem release).
**Evidência:** uma consulta pública de leitura em 02/12/2026 à busca de turmas do SIGAA
(`public/turmas/listar.jsf`), Graduação, Depto. de Ciência da Computação, 2026.2, pelo
mesmo fluxo da POC da #23 (`backend/app/scrapers/sigaa_poc.py`); leitura do código do
SuaGradeUnB (`unb-mds/2023-2-SuaGradeUnB`, branch `main`, último commit 15/02/2026).
**Diretrizes do PO (02/12/2026, nesta conversa):** o montador é feito **no próprio site**,
não por link para outro serviço, com implementação própria; a grade **não mostra vagas**: a pessoa monta a grade olhando disciplinas, turmas, horários e
professores.

## Conclusão

1. **Sim, os horários e as vagas estão em página pública e são raspáveis.** Estão na
   **mesma tabela** que o UnDb já raspa para turmas e professores. Não precisa de página,
   sessão ou login novos.
2. **Só o horário é necessário, e ele é barato de manter.** Sem vagas, não há dado volátil:
   o horário muda pouco no semestre e vem na mesma consulta que a importação já faz.
3. **Recomendação: construir no UnDb, com implementação própria:** horário coletado na
   importação, grade só no navegador e aviso de conflito. O diferencial do UnDb é a
   recomendação do professor ao lado de cada turma (AC35-03).

## O que a página mostra

Cabeçalho da tabela de resultado: `Código`, `Ano-Período`, `Docente`, `Horário`,
`Qtde Vagas Ofertadas`, `Qtde Vagas Ocupadas`, `Local`.

Exemplo da primeira linha (dado público de oferta, CIC0002 turma 01, 2026.2):

| Coluna | Valor na origem |
|---|---|
| Horário | `24T45 (10/08/2026 - 14/12/2026) Segunda-feira 16:00 às 17:50 Quarta-feira 16:00 às 17:50` |
| Vagas ofertadas | `50` |
| Vagas ocupadas | `33` |
| Local | `PJC BT 077` |

Medidas da consulta:

| Medida | Valor |
|---|---|
| Turmas reportadas / linhas na tabela | 108 / 108 |
| Linhas com código de horário (`\d+[MTN]\d+`) | 108 / 108 |
| Linhas com vagas numéricas | 108 / 108 |
| Linhas com mais de um intervalo de datas | 0 neste departamento (o SuaGradeUnB trata esse caso no parser; não verificado em outros) |
| Tempo total (sessão + formulário + busca) | 3,7 s |
| Tamanho da resposta | 190 KB |
| Unidades no seletor | 212 |

Formato do horário: código SIGAA `dias + turno + aulas` (`24T45` = segunda e quarta, tarde,
4ª e 5ª aulas), seguido do período de vigência e da forma por extenso. O texto por extenso
permite conferir a decodificação do código.

Observações: as células de horário, vagas e local **não têm classe CSS** (só `turma`,
`anoPeriodo` e `nome` têm); o parser precisa ler o horário por posição (4ª célula da
linha), o que é mais frágil a mudanças de layout. O parser atual da POC ignora essas
células. Vagas e local estão disponíveis, mas **não serão coletados** (diretriz do PO).

## Custo de atualização periódica

| Item | Estimativa |
|---|---|
| Coleta de um período, todas as unidades, sequencial | ≈ 212 consultas × 3–4 s ≈ **11–15 min**. A importação atual usa essa mesma consulta; o horário vem na mesma resposta, sem requisição extra |
| Mudança no parser | Ler uma célula a mais por linha (horário); testes com HTML fixo |
| Schema | Migração Alembic aditiva em `turmas`: `horario` (código SIGAA) e `horario_coletado_em`, ambas nulas |
| Frequência | A cada importação do semestre; uma nova coleta perto da matrícula cobre ajustes de horário |
| Banco (Neon) | Desprezível: duas colunas por turma, escritas só na importação |
| Risco | Mudança de layout do SIGAA quebra a leitura por posição; o teste com HTML fixo e a contagem "turmas encontradas × linhas" já usada na POC detectam isso |

Por que sem vagas: vaga ocupada muda o tempo todo na matrícula e, sem coleta diária, ficaria
errada; com coleta diária, multiplicaria a carga no SIGAA e no banco. Para quem monta a
grade, o SIGAA continua sendo onde se confere a vaga (AC35-04).

## Comparação: construir, integrar ou apontar

| Critério | Construir no UnDb | Integrar (API de outro projeto, como o SuaGradeUnB) | Apontar (link) |
|---|---|---|---|
| Atende às diretrizes do PO | **Sim** | Não: dados de terceiros | Não |
| Esforço | Médio | Médio; sem API pública com contrato estável | Mínimo |
| Diferencial (AC35-03) | Recomendação do professor ao lado da turma | Idem, se houver API | Fica fora da grade |
| Privacidade (AC35-01) | Grade só no navegador | Grade nossa, dados externos | Grade no outro serviço |
| Manutenção | Do time: uma coluna na importação e a tela | Acoplamento a projeto de outra turma | Nenhuma |

Conclusão: **construir**.

## Desenho proposto

- coletar o horário na mesma busca pública de turmas do semestre, sem login;
- guardar o código de horário do SIGAA e decodificá-lo no navegador em dia, início e fim de
  cada aula, conferindo com o texto por extenso da própria página;
- impedir duas turmas da mesma disciplina na grade e avisar choque de horário, dizendo com
  qual disciplina e turma;
- guardar a grade só no `localStorage`, com apagar e exportar;
- desenhar a grade semanal só com os dias e horários usados.

A grade usa só dados públicos, sem login no SIGAA e sem vagas. Mostra o percentual de
recomendação do professor (RF13, mínimo do RNF02) ao lado de cada turma; não sugere
"melhor grade" nem ordena turmas por recomendação (AC35-03); avisa a data da coleta e que o
SIGAA é a fonte oficial (AC35-04).

## Plano proposto para o RF35

1. **Backend — dados:** migração Alembic aditiva em `turmas` (`horario`,
   `horario_coletado_em`, nulas); o parser da importação passa a ler a 4ª célula; testes com
   HTML fixo, incluindo turma sem horário e mais de um intervalo de datas.
2. **Backend — leitura:** rota pública das turmas do semestre ativo por disciplina, com
   código da turma, professores, horário, data da coleta e o percentual de recomendação já
   existente, com o cache curto da #303.
3. **Frontend:** a pessoa busca disciplinas, vê as turmas com horário e professor (e a
   recomendação dele), adiciona à grade e recebe aviso de conflito. Grade semanal com
   tabela de texto equivalente (RNF08), apagar e exportar, tudo no navegador.
4. **Domínio:** decodificação do horário e detecção de conflito como funções puras em
   TypeScript, com testes próprios.

## Pendências

| Pendência | Quem |
|---|---|
| Dar release ao RF35 e atualizar a pendência no `requisitos.md` | PO |
| Confirmar com outros departamentos o caso de vários intervalos de data e turma sem horário | Quem implementar |

## Reproduzir

Com o fluxo de `coletar_ofertas_reais()` da POC, salvar o HTML da resposta do POST em vez de
apenas analisar, e contar as células de cada `tr.linhaPar`/`tr.linhaImpar` (contando a
partir de 1): 4 = horário, 5 = vazia, 6 = vagas ofertadas, 7 = vagas ocupadas, 8 = local. Consulta só de leitura; não
rodar em CI.
