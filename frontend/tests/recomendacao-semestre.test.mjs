// RF30 (#323): leitura e texto da recomendação por semestre.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const { lerRecomendacaoPorSemestre, descreverPonto, geometriaGrafico, rotuloSemestreCurto } = await import(pathToFileURL(join(process.env.AVALIACAO_TEST_BUILD, 'recomendacao-semestre.js')));

const resposta = (semestres) => ({ professor_id: 'p', disciplina_id: 'd', minimo_avaliacoes: 3, semestres });
const sim = (semestre, recomenda, total_avaliacoes = 3) => ({ semestre, dados_suficientes: true, recomenda, total_avaliacoes });
const nao = (semestre) => ({ semestre, dados_suficientes: false });

test('AC30-05: lê pontos com e sem dados suficientes, sem inventar valor', () => {
  const dados = lerRecomendacaoPorSemestre(resposta([nao('2025.1'), sim('2025.2', 67)]));
  assert.equal(dados.minimoAvaliacoes, 3);
  assert.deepEqual(dados.pontos, [
    { semestre: '2025.1', dadosSuficientes: false },
    { semestre: '2025.2', dadosSuficientes: true, recomenda: 67, totalAvaliacoes: 3 },
  ]);
});

test('rejeita contrato incompatível, valor fora de 0–100 ou contagem abaixo do mínimo', () => {
  for (const ruim of [null, {}, resposta(null), resposta([sim('2025/1', 50)]), resposta([sim('2025.1', 101)]),
    resposta([sim('2025.1', 50, 2)]), resposta([{ semestre: '2025.1', dados_suficientes: true }]), resposta([sim('2025.1', 49.5)])]) {
    assert.throws(() => lerRecomendacaoPorSemestre(ruim), /incompatível/);
  }
});

test('AC30-07: texto equivalente por semestre, inclusive dados insuficientes', () => {
  assert.equal(descreverPonto({ semestre: '2025.1', dadosSuficientes: false }, 3), 'Dados insuficientes (mínimo de 3 avaliações)');
  assert.equal(descreverPonto({ semestre: '2025.2', dadosSuficientes: true, recomenda: 67, totalAvaliacoes: 3 }, 3), '67% recomendam, com base em 3 avaliações');
  assert.equal(rotuloSemestreCurto('2025.2'), '2025/2');
});

test('o gráfico só liga semestres vizinhos com valor e não inventa ponto nos insuficientes', () => {
  const { pontos } = lerRecomendacaoPorSemestre(resposta([sim('2024.1', 100), sim('2024.2', 0), nao('2025.1'), sim('2025.2', 50)]));
  const g = geometriaGrafico(pontos);
  assert.equal(g.xs.length, 4);
  assert.deepEqual(g.trechos.map((t) => t.length), [2, 1]);
  assert.equal(g.trechos[0][0].y, g.topo);
  assert.equal(g.trechos[0][1].y, g.base);
  assert.equal(g.trechos[1][0].y, (g.topo + g.base) / 2);
  assert.ok(g.xs.every((x, i) => i === 0 || x > g.xs[i - 1]));
  const unico = geometriaGrafico([pontos[0]]).xs[0];
  assert.ok(unico > g.xs[0] && unico < g.xs[3], 'um único semestre fica centrado na área do gráfico');
});
