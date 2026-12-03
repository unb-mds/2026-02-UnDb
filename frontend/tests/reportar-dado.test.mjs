// RF34: atalho "Reportar dado incorreto" para o formulário do RF25.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const { alvoDaPagina, hrefReportarDado, lerPreenchimentoContato, TAMANHO_MAXIMO_ALVO } = await import(pathToFileURL(join(process.env.AVALIACAO_TEST_BUILD, 'reportar-dado.js')));

test('AC34-01: atalho abre /contato com DADO_INCORRETO e a referência da página', () => {
  const alvo = alvoDaPagina('Disciplina FGA0138 — MDS (ID 1)', '/disciplinas/1');
  const url = new URL(hrefReportarDado(alvo), 'https://undb.app.br');
  assert.equal(url.pathname, '/contato');
  assert.equal(url.hash, '#nova-solicitacao');
  assert.deepEqual([...url.searchParams.keys()].sort(), ['alvo', 'categoria']);
  assert.equal(url.searchParams.get('categoria'), 'DADO_INCORRETO');
  assert.equal(url.searchParams.get('alvo'), 'Disciplina FGA0138 — MDS (ID 1) — /disciplinas/1');
});
test('alvo respeita o limite do RF25', () => {
  assert.equal(alvoDaPagina('x'.repeat(2000), '/p').length, TAMANHO_MAXIMO_ALVO);
  assert.equal(new URL(hrefReportarDado('y'.repeat(2000)), 'https://a.b').searchParams.get('alvo').length, TAMANHO_MAXIMO_ALVO);
});
test('pré-preenchimento aceita só categorias do RF25 e ignora o resto', () => {
  assert.deepEqual(lerPreenchimentoContato({ categoria: 'DADO_INCORRETO', alvo: '  Professor X — /professores/1 ' }), { categoria: 'DADO_INCORRETO', alvo: 'Professor X — /professores/1' });
  assert.deepEqual(lerPreenchimentoContato({ categoria: 'INVENTADA', alvo: '   ' }), {});
  assert.deepEqual(lerPreenchimentoContato({ categoria: 'toString' }), {});
  assert.deepEqual(lerPreenchimentoContato({ categoria: ['OUTRA', 'DADO_INCORRETO'], alvo: ['a', 'b'] }), { categoria: 'OUTRA', alvo: 'a' });
  assert.deepEqual(lerPreenchimentoContato({ email: 'x@y', descricao: 'z' }), {});
});
