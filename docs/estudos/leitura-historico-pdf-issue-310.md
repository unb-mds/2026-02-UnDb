# Leitura do histórico do SIGAA em PDF no navegador — #310

**Data:** 02/12/2026
**Alimenta:** #317 (RF29), #327 (RF28), RF36.
**Estado:** **concluído, com limites.** O critério original de 5 históricos de cursos e
épocas diferentes foi reduzido a **3 pessoas** por dificuldade de obter históricos (Nicolas,
02/12/2026). Foram testados 4 históricos de 3 pessoas. Limite: as 3 são da mesma unidade
(FCTE, engenharias), com ingresso em 2025–2026, sem verão, trancamento, monitoria nem perfil
inicial ≠ 0. A variação entre unidades e épocas antigas **não foi medida**.

## Conclusão

- **Viável no dispositivo.** O histórico do SIGAA tem camada de texto com posição de cada
  trecho. Com PDF.js, a leitura de um histórico de 3 páginas levou 20–45 ms no Node, sem
  enviar o arquivo a lugar algum.
- **Biblioteca:** `pdfjs-dist` (Mozilla PDF.js, Apache-2.0), mesma do CalculaIRA (5.6.205).
- **Decisão recomendada: reaproveitar o leitor do CalculaIRA, reescrito como módulo
  TypeScript**, e não copiar o arquivo como está. O algoritmo de colunas é aproveitável e
  já acerta IRA e MP oficiais; mas ele foi feito para o IRA e **descarta o professor**, que
  é o dado principal do RF28. A reescrita é pequena (≈180 linhas) e passa a ter um único
  extrator para RF28, RF29 e RF36 (AC29-09).
- **Bloqueio de licença:** o repositório `nicolaszanin06/calcula_ira` é público mas **não tem
  licença**. Como o autor é integrante do time, basta ele declarar a cessão (ou publicar com
  MIT) antes de o código entrar no UnDb.

## Biblioteca e tamanho

| Arquivo (PDF.js 5.6.205, minificado) | Bruto | gzip |
|---|---|---|
| `pdf.js` (API) | 420 KiB | 120 KiB |
| `pdf.worker.js` | 1.215 KiB | 360 KiB |
| **Total** | **1,6 MiB** | **≈ 480 KiB** |

Recomendação de integração no Next.js:

- `pdfjs-dist` como dependência, com **import dinâmico só ao clicar em "Importar
  histórico"**. Nenhuma página pública paga esse custo; só a tela do RF28/RF29.
- Worker servido como arquivo estático do próprio site (sem CDN externo), com
  `isEvalSupported: false`, como no CalculaIRA.
- Só `getTextContent()`: não renderizar páginas (sem canvas), o que dispensa as partes
  gráficas da biblioteca.
- Limites mantidos do CalculaIRA: até 10 MB e 50 páginas; PDF com senha ou sem texto
  (escaneado) recebe mensagem e não há OCR.

## O que o histórico traz (estrutura, sem valores)

Levantado em históricos reais de 3 e 4 páginas, emitidos pelo SIGAA em 2025–2026.

| Bloco | Conteúdo | Uso |
|---|---|---|
| Cabeçalho | Nome, matrícula, CPF, RG, data de nascimento, nacionalidade, curso, currículo, forma e período de ingresso, perfil inicial, status | **Só** período de ingresso e perfil inicial são lidos (peso do semestre no RF29). O resto é descartado |
| Índices | IRA e MP oficiais | Conferência do cálculo (RF29) |
| Componentes Cursados/Cursando | Por linha: período, símbolo de módulo, código, nome, **professor(es) com título e carga `(Nh)`**, CH, turma, frequência, nota/menção, situação | RF28 (disciplina, professor, situação, turma), RF29 (créditos, menção, semestre), RF36 (código) |
| Carga Horária Integralizada/Pendente | Exigido e integralizado por obrigatória, optativa e complementar | AC29-11. Confirmado: o histórico traz **exigido e integralizado** por tipo, e o leitor atual os lê |
| Componentes obrigatórios pendentes | Lista do currículo | Possível insumo do RF36 |
| Rodapé | Código de autenticação | Não usado (decisão do RF28) |

Professores: o texto traz o nome precedido de título (`Dr.`, `Dra.`, `MSc.` …) e seguido de
`(Nh)`; foram 23 ocorrências para 24 linhas no histórico maior. Disciplinas com mais de um
professor trazem um nome por linha, o que bate com o AC28-09 (um item por professor).

## Resultado com o leitor do CalculaIRA

| Histórico | Páginas | Linhas candidatas | Importadas | Avisos | IRA = oficial | MP = oficial |
|---|---|---|---|---|---|---|
| A (pessoa 1, mais recente) | 3 | 25 | 24 (+1 carga zero ignorada) | 0 | Sim | Sim |
| B (pessoa 1, mais antigo) | 3 | 12 | 11 (+1 ignorada) | 1 | Sim | **Não** |
| C (pessoa 2) | 3 | 20 | 19 (+1 ignorada) | 2 | Sim | Sim |
| D (pessoa 3) | 3 | 13 | 11 (+1 ignorada) | 2 | Sim | Sim |

Resumo: IRA igual ao oficial em 4 de 4; MP em 3 de 4. Das 70 linhas, 65 importadas, 4
ignoradas de propósito (carga zero, como ENADE) e 1 recusada com aviso; nenhuma menção
atribuída por suposição.

Achados:

1. **Símbolo `e` não é desconhecido.** A legenda do próprio histórico define `*` componente
   optativo, `e` componente equivalente a obrigatório, `&` equivalente a optativo, `#`
   componente eletivo, `@` atividade obrigatória, um símbolo para atividade optativa (não
   legível na extração de texto) e `%` equivalente a complementar. O CalculaIRA não conhece
   `e` e avisa "confira o módulo", mas o trata como integrante, que é o correto. Em C e D,
   com `e`, a MP bate.
2. **A MP divergente em B tem causa não identificada.** Testei tirar cada disciplina da MP,
   uma por vez, e nenhuma faz o valor bater; logo não é o símbolo `e`, como este estudo
   afirmava antes. B foi emitido quando a pessoa estava no curso "Engenharia" (ciclo
   básico) e A, depois da mudança para Engenharia de Software; a hipótese é a MP "em um dado
   curso" (#311, D9), mas C e D, no mesmo ciclo básico, batem. Sem um caso que reproduza, a
   prévia deve mostrar a MP oficial ao lado da calculada e não a substituir.
3. **Componente aprovado sem menção** (situação `APR`, nota `--`, símbolo `#`, em D) é
   recusado com "menção ou situação não reconhecida". Para o IRA está certo (sem menção,
   fica fora), mas a linha some: perde as horas da integralização (AC29-11) e o item do
   RF28. A reescrita deve importar a linha sem menção.
4. Professores: itens com título docente por linha de componente foram 23/25, 10/12, 19/20
   e 12/13. A diferença bate com as linhas sem professor (ENADE e atividade), mas não
   conferi professor a professor.

## Descarte de dados pessoais

O leitor do CalculaIRA já não guarda nome, matrícula, CPF nem data de nascimento: ele
consome o texto inteiro só para achar `Ano/Período Letivo Inicial`, `Perfil Inicial`, `IRA` e
`MP`, e o resultado contém apenas `rows`, índices e avisos. Para o UnDb, a regra de
implementação proposta para o #327/#317:

1. O extrator recebe os itens de texto e devolve **somente** um objeto tipado com
   disciplinas (código, nome, professores, turma, período, CH, menção, situação, símbolo),
   período de ingresso, perfil inicial, IRA/MP oficiais e totais de carga horária.
2. Nenhum campo do cabeçalho além de ingresso e perfil inicial existe no tipo de saída.
   Teste unitário falha se a saída contiver texto do cabeçalho.
3. Bytes do PDF e itens de texto vivem só na função e são liberados (`task.destroy()`).
4. Nenhuma requisição de rede durante a leitura (teste com `fetch` bloqueado).
5. Ao gravar no servidor (RF28), só `disciplina_id` e `professor_id` (AC28-02).

## O que muda na reescrita

| Item | CalculaIRA hoje | Necessário |
|---|---|---|
| Professor | Filtrado do nome (`Dr.`, `MSc.`, `(Nh)` descartados) | Extrair cada professor, sem título nem carga, para casar com o catálogo (RF23, AC28-10) |
| Situação | Usada só para virar menção | Mantida para a pré-seleção do AC28-09 (APR, REP, REPF, REPMF, MATR, TRANC, CANC, DISP, CUMP…) |
| Turma | Ignorada | Lida (desambiguação do professor, AC28-03) |
| Código da disciplina | Só na integralização | Sempre, para casar com `disciplinas` |
| Verão `AAAA.4` | Linha descartada com aviso | Ler; peso do semestre depende da regra pendente na #311 (D5) |
| Símbolos de módulo | Conhece `#`, `*`, `&`, `@`, `%`, `§`; `e` gera aviso | Usar a legenda do histórico (inclui `e` = equivalente a obrigatório); símbolo fora dela marca "conferir módulo" na prévia |
| Aprovado sem menção (`APR` com `--`) | Linha recusada | Importar sem menção: fora do IRA, dentro da integralização e do RF28 |
| MP | Calculada | Mostrar a oficial ao lado; divergência é aviso, não erro (achado 2) |
| Formato | Script global (IIFE) | Módulo TS puro, testável no Vitest/Jest, separado da UI |

## Protocolo (para completar o critério)

Objetivo: medir a variação de layout. O teste roda **no computador de quem recebe o PDF**,
com consentimento do titular, e registra só a linha da tabela abaixo. Nenhum PDF, nome ou
valor de índice entra no repositório; o PDF é apagado depois do teste se o titular pedir.

```powershell
node scripts/medir-leitura-historico.cjs "<pasta do CalculaIRA>" "<historico.pdf>"
```

O script imprime só contagens e comparações (sim/não) e os avisos do leitor.

Os casos não cobertos (outras unidades, ingresso antigo, verão, trancamento, monitoria,
perfil inicial ≠ 0) ficam como limite conhecido. A prévia (AC28-04, AC29-04) é a defesa: a
pessoa confere e corrige antes de salvar. Qualquer histórico novo pode ser medido com o
mesmo script e somado à tabela.

| Hist. | Curso (unidade) | Ingresso (ano) | Páginas | Casos especiais | Linhas | Importadas | Professores lidos/esperados | IRA = oficial | MP = oficial | Avisos |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Eng. de Software (FCTE) | 2025 | 3 | — | 25 | 24 | 23/25 | Sim | Sim | 0 |
| B | Engenharia, ciclo básico (FCTE) | 2025 | 3 | Emissão anterior à mudança de curso | 12 | 11 | 10/12 | Sim | Não | 1 |
| C | Engenharia, ciclo básico (FCTE) | 2025 | 3 | — | 20 | 19 | 19/20 | Sim | Sim | 2 |
| D | Engenharia, ciclo básico (FCTE) | 2026 | 3 | Componente aprovado sem menção | 13 | 11 | 12/13 | Sim | Sim | 2 |

Critério de aceite proposto para a leitura: em cada histórico, 100% das disciplinas com
carga reconhecidas ou listadas como aviso (nunca atribuídas por suposição), IRA igual ao
oficial em 4 casas e professores lidos em pelo menos 95% das linhas que têm professor.
Resultado com o leitor atual: atendido nos 4 históricos quanto a linhas e IRA; a contagem de
professores é indicativa (achado 4).

## Pendências

| Pendência | Quem |
|---|---|
| Atualizar o critério na issue #310 (5 → 3 pessoas) | Nicolas |
| Licença do CalculaIRA (cessão ou MIT) | Nicolas |
| Medir históricos de outras unidades, ingresso antigo, verão e trancamento quando aparecerem | Time, com o mesmo script |
| Causa da MP divergente em B | Sem dono; tratar como aviso na prévia |
| Regra de semestre para verão e trancamento | #311 (D4, D5) |

## Reproduzir

O teste usou os arquivos do CalculaIRA (`vendor/pdf.js`, `vendor/pdf.worker.js`,
`pdf-import.js`, `calculator.js`) carregados no Node 22 com stubs mínimos de `DOMMatrix`,
`Path2D` e `ImageData`, chamando `getTextContent()` em cada página e depois
`HistoryPDF.parse()` e `IRACalculator.calculate()`. O script está em
`scripts/medir-leitura-historico.cjs` e imprime só contagens, comparações booleanas e os
avisos do leitor (que podem citar o código de uma disciplina, nunca dado pessoal). Os testes do próprio CalculaIRA (`node pdf-import.test.js` etc.)
passam.
