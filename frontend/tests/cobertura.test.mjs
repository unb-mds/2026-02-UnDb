// RF32: leitura e texto do painel público de cobertura.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const { lerCobertura, formatarPercentual, descreverIndicador, formatarAtualizacao } = await import(pathToFileURL(join(process.env.AVALIACAO_TEST_BUILD, 'cobertura.js')));

const ind = (total, com_minimo, percentual) => ({ total, com_minimo, percentual });
const resposta = (unidades = []) => ({ minimo_avaliacoes: 3, atualizado_em: '2026-12-03T21:00:00Z', professores: ind(3, 1, 33.3), disciplinas: ind(0, 0, null), unidades });

test('AC32-02: unidades em ordem alfabética, mesmo que a API mande outra ordem', () => {
  const painel = lerCobertura(resposta([
    { codigo: 'Z', nome: 'Zoologia', professores: ind(1, 1, 100), disciplinas: ind(1, 0, 0) },
    { codigo: 'E', nome: 'Ética', professores: ind(2, 0, 0), disciplinas: ind(0, 0, null) },
    { codigo: 'C', nome: 'Computação', professores: ind(4, 1, 25), disciplinas: ind(1, 1, 100) },
  ]));
  assert.deepEqual(painel.unidades.map(u => u.codigo), ['C', 'E', 'Z']);
  assert.equal(painel.minimoAvaliacoes, 3);
});
test('rejeita resposta malformada ou inconsistente', () => {
  assert.throws(() => lerCobertura(null));
  assert.throws(() => lerCobertura({ ...resposta(), atualizado_em: 'ontem' }));
  assert.throws(() => lerCobertura({ ...resposta(), professores: ind(1, 2, 200) }));
  assert.throws(() => lerCobertura({ ...resposta(), professores: ind(2, 1, null) }));
  assert.throws(() => lerCobertura(resposta([{ codigo: '', nome: 'X', professores: ind(0, 0, null), disciplinas: ind(0, 0, null) }])));
});
test('AC32-03 e AC32-05: texto mostra só quem atingiu o mínimo, com percentual e data', () => {
  assert.equal(descreverIndicador({ total: 40, comMinimo: 12, percentual: 30 }, 'professor', 'professores'), '12 de 40 professores (30,0%)');
  assert.equal(descreverIndicador({ total: 1, comMinimo: 0, percentual: 0 }, 'disciplina', 'disciplinas'), '0 de 1 disciplina (0,0%)');
  assert.equal(descreverIndicador({ total: 0, comMinimo: 0, percentual: null }, 'disciplina', 'disciplinas'), 'Sem disciplinas no catálogo');
  assert.equal(formatarPercentual(66.7), '66,7%');
  assert.equal(formatarPercentual(null), '—');
  assert.match(formatarAtualizacao(new Date('2026-12-03T21:00:00Z')), /03\/12\/2026.*18:00/);
});
