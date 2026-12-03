# Fórmula do IRA na Resolução CEG nº 0001/2020 — #311

**Data:** 02/12/2026
**Alimenta:** RF29 (AC29-05), `specs.md` seção 13 (RF29).
**Fonte primária:** Resolução da Câmara de Ensino de Graduação nº 0001/2020, SEI nº 6042700,
publicada no Boletim de Atos Oficiais da UnB em 07/12/2020
(<https://deg.unb.br/wp-content/uploads/resolucao_ceg_0001_2020.pdf>, link da página
"IRA – Índice de Rendimento Acadêmico" do DEG).

> As fórmulas dos Arts. 2º e 3º são **imagens** dentro do PDF; a camada de texto não as
> contém. Foram lidas a partir das imagens extraídas do próprio arquivo. Quem conferir com
> `pdftotext` verá os artigos sem fórmula.

## Conclusão

A fórmula registrada no RF29 está **correta** quanto à estrutura, às menções e ao teto do
peso. Três pontos do RF29 **não estão na resolução** e são convenção do produto ou do
SIGAA: a conversão de horas em créditos, a exclusão da monitoria pelo nome e a forma de
contar o semestre. O AC29-05 não precisa mudar; o texto do RF29 e do `specs.md` deve
separar o que é da resolução e o que é convenção (proposta no fim).

## O que a resolução diz

| Item | Texto da resolução | Artigo |
|---|---|---|
| Objeto | Define o IRA e a Média Ponderada (MP) e suas fórmulas | Art. 1º |
| Significado | IRA = rendimento acadêmico geral; MP = rendimento específico em um dado curso | Art. 1º, §§ 1º e 2º |
| Escala | Ambos de 0 a 5 | Arts. 2º e 3º |
| **IRA** | Σ(Eᵢ · Crᵢ · Seᵢ) ÷ Σ(Crᵢ · Seᵢ), i = 1..n | Art. 2º (imagem) |
| n (IRA) | "número de disciplinas cursadas com menção pelo estudante" | Art. 2º, legenda |
| Eᵢ | SS = 5, MS = 4, MM = 3, MI = 2, II = 1, SR = 0 | Arts. 2º e 3º, legenda |
| Crᵢ | "número de créditos da i-ésima disciplina" | Art. 2º, legenda |
| Seᵢ | "semestre no qual a i-ésima disciplina foi cursada, sendo 6 (seis) seu valor máximo" | Art. 2º, legenda |
| **MP** | Σ(Dᵢ · Eᵢ) ÷ Σ Dᵢ, i = 1..n, só módulo integrante | Art. 3º (imagem) |
| n (MP) | disciplinas do módulo integrante cursadas com menção | Art. 3º, legenda |
| Dᵢ | créditos da i-ésima disciplina do módulo integrante | Art. 3º, legenda |
| Obrigatória × optativa | Não são contabilizadas de forma distinta na MP | Art. 3º, § 1º |
| Módulo livre | Fica fora da MP | Art. 3º, § 2º |
| Casos omissos | Resolvidos pelo DEG, com recurso à CEG | Art. 4º |
| Vigência | Na data da publicação (07/12/2020). Não há cláusula de revogação nem regra de transição | Art. 5º |

## O que a resolução **não** diz

1. **Conversão de horas em créditos.** A resolução fala em "número de créditos", sem
   definir créditos. A regra 15 h = 1 crédito vem do Portal SIG (dúvidas frequentes), não
   desta resolução.
2. **Como contar o semestre (Seᵢ).** Não diz se a contagem parte do ingresso, se períodos
   trancados ou de afastamento contam, se o período de verão (`AAAA.4`, ver
   `correcao-periodos-verao-issue-207.md`) conta como semestre, nem como tratar perfil
   inicial diferente de zero (transferência, mudança de curso).
3. **Lista de exclusões.** Não há lista. A exclusão decorre da definição de n
   ("cursadas **com menção**") e de Eᵢ ter só seis valores: CC, TR, TJ e disciplinas em
   andamento ficam fora porque não têm uma das seis menções. **Monitoria não é citada**:
   se ela aparecer no histórico com uma das seis menções, pela letra da resolução entraria
   no IRA.
4. **Módulo livre no IRA.** Só é excluído da MP (Art. 3º, § 2º). Pela resolução, entra no IRA.
5. **Repetição.** Não trata de forma especial; cada disciplina cursada com menção é um termo
   da soma, então cada tentativa conta.
6. **Trancamento.** Não há fator de penalização por trancamento; TR não tem menção e,
   portanto, não entra na soma.

## Divergências do CalculaIRA

Conferência do código em `calculator.js` e `pdf-import.js` do CalculaIRA (cópia local de
21/11/2026). "Convenção" = escolha da ferramenta, não exigência da resolução.

| # | Ponto | Resolução | CalculaIRA | Avaliação |
|---|---|---|---|---|
| D1 | Fórmula, menções, teto 6 | Art. 2º | `min(semestre, 6)`, SS..SR = 5..0 | Igual |
| D2 | Créditos | Não define | horas ÷ 15; rejeita carga não múltipla de 15 | Convenção correta (Portal SIG); deixar registrado como tal |
| D3 | Monitoria | Não cita | Excluída pelo nome (`/^monitoria/`) | **Divergência possível.** Só é igual se a monitoria nunca vier com menção no histórico. Conferir em históricos com monitoria (#310) |
| D4 | Semestre | "semestre no qual foi cursada" | Ordinal do período desde o ingresso (`ano×2+período`), contando períodos sem matrícula | Convenção. Igual ao oficial nos históricos testados; não testado com trancamento geral |
| D5 | Período de verão `.4` | Não trata | Âncora aceita `\d{4}\.\d`, mas a conversão só aceita `.1`/`.2`; a linha é descartada com aviso | **Divergência.** Disciplina de verão com menção fica fora do IRA. Precisa de regra (o SIGAA conta verão como semestre?) e de histórico com verão |
| D6 | Perfil inicial ≠ 0 | Não trata | Só emite aviso | Pendência; casos de transferência exigem conferência manual |
| D7 | Módulo livre no IRA | Entra | Entra | Igual |
| D8 | Módulo livre na MP | Fora (§ 2º) | Fora quando há `#` (componente eletivo, pela legenda do histórico) | Igual. O símbolo `e` (equivalente a obrigatório) gera aviso, mas é tratado como integrante, o que está certo |
| D9 | MP "em um dado curso" | Por curso | Todas as disciplinas integrantes do histórico | Divergência só para quem mudou de curso; documentar como limite |
| D10 | Em andamento, CC, TR, TJ | Fora (sem menção) | Fora | Igual |

## Evidência de conferência com o histórico oficial

Teste local de 02/12/2026, sem enviar arquivo: leitor e calculadora do CalculaIRA rodando
no Node sobre quatro históricos reais de três pessoas (detalhes no estudo da #310).
Nenhum valor pessoal é reproduzido aqui.

| Histórico | Disciplinas importadas | IRA calculado = IRA impresso | MP calculada = MP impressa |
|---|---|---|---|
| A (pessoa 1, recente) | 24 de 25 linhas (1 ignorada: carga zero) | Sim, 4 casas | Sim, 4 casas |
| B (pessoa 1, antigo) | 11 de 12 linhas | Sim, 4 casas | **Não** |
| C (pessoa 2) | 19 de 20 linhas | Sim, 4 casas | Sim, 4 casas |
| D (pessoa 3) | 11 de 13 linhas | Sim, 4 casas | Sim, 4 casas |

**A fórmula do IRA reproduz o valor oficial nos 4 históricos.** A MP de B diverge e a causa
não foi identificada: tirar qualquer disciplina da MP, uma por vez, não fecha o valor. B foi
emitido antes de uma mudança de curso; a hipótese é o D9 (MP "em um dado curso"), não
comprovada. Por isso a ferramenta deve mostrar a MP oficial ao lado da calculada.

Limite: uma unidade (FCTE), ingressos 2025–2026, sem verão, trancamento, monitoria ou perfil
inicial ≠ 0. Não comprova D3, D4 com trancamento, D5 nem D6.

## Proposta de texto (para validação do time)

Sem mudar o AC29-05. Ajuste da descrição do RF29 em `docs/requisitos.md` e, depois, do
`specs.md` seção 13:

> O cálculo segue a Resolução CEG nº 0001/2020: IRA = Σ(menção × créditos × peso) ÷
> Σ(créditos × peso), com peso igual ao semestre em que a disciplina foi cursada, limitado
> a 6, e menções SS = 5, MS = 4, MM = 3, MI = 2, II = 1 e SR = 0. Entram só disciplinas
> cursadas com uma dessas menções, por isso CC, TR, TJ e disciplinas em andamento ficam
> fora. **Convenções do produto, não definidas pela resolução:** créditos = carga horária ÷ 15
> (Portal SIG); semestre contado em períodos letivos desde o ingresso; monitoria fora do
> cálculo. Casos omissos são do DEG.

## Pendências que este estudo deixa

| Pendência | Onde resolver |
|---|---|
| Monitoria aparece com menção no histórico? (D3) | Histórico com monitoria, medido com `scripts/medir-leitura-historico.cjs` |
| Verão `.4` conta como semestre no IRA oficial? (D5) | Histórico com verão; consulta ao DEG se o histórico não esclarecer |
| Trancamento geral e perfil inicial ≠ 0 (D4, D6) | Histórico com esses casos |
| Causa da MP divergente no histórico B (hipótese D9) | Sem dono; a prévia mostra a MP oficial |
| Aplicar a proposta de texto acima | Time valida; depois `docs/requisitos.md` → `specs.md` |

## Reproduzir

1. Baixar o PDF da resolução no endereço acima.
2. `pdftotext -layout resolucao_ceg_0001_2020.pdf -` mostra os artigos, sem as fórmulas.
3. As fórmulas estão nos dois XObjects de imagem RGB (848×259 e 868×230 px) da página 1;
   qualquer leitor de PDF as mostra visualmente.
