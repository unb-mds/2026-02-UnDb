# Ata — revalidação da decisão de 09/09 e alterações do RNF01 e do RF01 (#308)

> **Aprovação relatada.** Nicolas informou em 02/12/2026 que o time aprovou os dois textos
> na reunião da tarde, por WhatsApp. Presentes, horário e eventuais ajustes não foram
> informados; os campos `______` podem ser completados pela equipe.

| Campo | Informação |
| --- | --- |
| Data | 02/12/2026 (quarta-feira), à tarde |
| Horário/duração | Não informados |
| Local ou plataforma | WhatsApp (reunião por mensagens) |
| Objetivo | Aprovar, ajustar ou recusar o texto proposto do RNF01 e do RF01, que desbloqueia o RF28 |
| Issue | [#308](https://github.com/unb-mds/2026-02-UnDb/issues/308) |

## Presentes

______

**Ausentes:** ______

## Contexto

- Decisão de acesso de 09/09/2026 (`docs/requisitos.md`, seção 11): "matrícula, CPF e
  histórico acadêmico não são coletados". A própria decisão prevê reavaliação na validação
  da release, com correções para a R2.
- O RF28 propõe guardar na conta, no servidor, só disciplina e professor (AC28-02), com
  consentimento específico e revogável (AC28-01).
- O anonimato do produto é a não exposição pública de quem avaliou (RNF01 e RNF02). A conta
  já guarda nome e e-mail institucional, então a lista do RF28 não aumenta a
  identificabilidade. A alteração trata de minimização.

## Pauta

1. Confirmar a leitura: o que a decisão de 09/09 protege (não coleta no cadastro e não
   guarda dados pessoais do documento) e o que o RF28 muda (guardar disciplina e professor
   da lista da própria pessoa, depois do cadastro, com consentimento).
2. Votar o texto proposto do RF01.
3. Votar o texto proposto do RNF01.
4. Registrar a consequência para o RF28, o RF31 e as issues #324 a #329.

## Texto em votação

| Item | Texto vigente (09/09) | Texto proposto |
|---|---|---|
| RNF01, 2ª frase | O sistema não deve armazenar matrícula, CPF ou histórico acadêmico. | O servidor não deve armazenar matrícula, CPF nem os demais dados pessoais do documento do histórico (nome, documento de identidade, data de nascimento). Dados acadêmicos, como disciplinas cursadas, IRA e menções, só podem ser armazenados no servidor para uma finalidade definida em requisito próprio, com consentimento específico e revogável; o RF28 é o primeiro caso. |
| RF01, última frase | Não devem ser solicitados matrícula, CPF ou histórico acadêmico. | Não devem ser solicitados no cadastro matrícula, CPF ou histórico acadêmico. A importação opcional do histórico ocorre depois do cadastro, nos limites do RF28. |

## Pontos de atenção para a discussão

- O RNF01 proposto abre a porta para outros dados acadêmicos no servidor, desde que cada
  um tenha requisito próprio e consentimento específico. A expansão prevista (simulação de
  IRA, por exemplo) não está aprovada por este texto.
- Moderação e atendimento não veem a lista de outra pessoa (AC28-07).
- Declarar ou importar não libera nem bloqueia avaliação e não verifica que a pessoa cursou
  (AC28-06).
- Reter a lista até a revogação difere da janela de sete dias da #266; essa decisão é
  pendência separada do PO.

## Decisão

Fonte: relato de Nicolas sobre a reunião de 02/12/2026 por WhatsApp. Não há registro individual de votos.

| Item | Aprovado | Ajustado | Recusado | Observação |
| --- | --- | --- | --- | --- |
| RF01 | [x] | [ ] | [ ] | Texto proposto, sem ajuste informado |
| RNF01 | [x] | [ ] | [ ] | Texto proposto, sem ajuste informado |

Votos/posições individuais (opcional): ______

## Consequências

- **Se aprovado:** manter as alterações em `docs/requisitos.md`; atualizar o estado do RF28
  e a pendência correspondente; liberar as #324 a #328 (RF28) e a #329 (RF31); a
  regeneração do `specs.md` e a revisão de `docs/transparencia.md` e do `CLAUDE.md` seguem
  na #332.
- **Se ajustado:** registrar o texto final aqui e substituir o texto aplicado em
  `docs/requisitos.md`.
- **Se recusado:** reverter RNF01 e RF01 ao texto vigente; RF28 e RF31 passam a ser só
  lista local no navegador, sem gravação no servidor; reavaliar o escopo das #324 a #329.

## Encaminhamentos

| Ação | Responsável | Prazo |
| --- | --- | --- |
| Atualizar `docs/requisitos.md` conforme a decisão | ______ | ______ |
| Comentar a decisão na #308 e fechá-la | ______ | ______ |
| Desbloquear ou replanejar #324 a #329 | ______ | ______ |
