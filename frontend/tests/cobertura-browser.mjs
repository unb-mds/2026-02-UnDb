// RF32: página pública de cobertura com API sintética; a regra real é testada no backend.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { mkdir, writeFile } from 'node:fs/promises';
import { comNavegador } from './browser-session.mjs';
import { contrasteTexto } from './browser-contrast.mjs';

const ind = (total, com_minimo, percentual) => ({ total, com_minimo, percentual });
let falhar = false;
// A API manda as unidades fora de ordem: a página tem de mostrar em ordem alfabética.
const cobertura = {
  minimo_avaliacoes: 3, atualizado_em: '2026-12-03T21:00:00Z',
  professores: ind(57, 12, 21.1), disciplinas: ind(130, 9, 6.9),
  unidades: [
    { codigo: 'ZOO', nome: 'Departamento de Zoologia', professores: ind(10, 9, 90), disciplinas: ind(20, 1, 5) },
    { codigo: 'FGA', nome: 'Faculdade do Gama - Campus Universitário do Gama com nome institucional longo', professores: ind(40, 3, 7.5), disciplinas: ind(100, 8, 8) },
    { codigo: 'EST', nome: 'Departamento de Estatística', professores: ind(7, 0, 0), disciplinas: ind(0, 0, null) },
  ],
};
const fixture = createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  res.setHeader('Content-Type', 'application/json'); res.setHeader('Access-Control-Allow-Origin', 'http://localhost:3100'); res.setHeader('Access-Control-Allow-Credentials', 'true');
  const send = (s, b) => res.writeHead(s).end(JSON.stringify(b));
  if (url.pathname === '/api/cobertura') return falhar ? send(500, { detail: 'erro' }) : send(200, cobertura);
  if (url.pathname === '/api/auth/sessao') return send(200, { autenticado: false });
  return send(404, { detail: 'Não encontrado' });
});

await comNavegador({ fixture, executar: async ({ cdp, avaliar, aguardar }) => {
  const navegar = async path => { await cdp('Page.navigate', { url: 'http://localhost:3100' + path }); await aguardar(() => avaliar(`location.pathname===${JSON.stringify(path)} && !!document.querySelector('main h1')`), path); };
  for (const tema of ['dark', 'light']) for (const width of [320, 390, 768, 1440]) {
    await cdp('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 768 });
    await navegar('/cobertura');
    const classe = tema === 'light' ? 'light' : 'dark';
    if (await avaliar(`!document.documentElement.classList.contains(${JSON.stringify(classe)})`)) {
      await avaliar(`localStorage.setItem('undb-tema',${JSON.stringify(tema === 'light' ? 'claro' : 'escuro')})`); await navegar('/cobertura');
    }
    assert.equal(await avaliar(`document.documentElement.classList.contains(${JSON.stringify(classe)})`), true, `tema ${tema}`);
    // RNF08: sem rolagem lateral da página em nenhuma largura.
    assert.equal(await avaliar('document.documentElement.scrollWidth <= innerWidth'), true, `sem rolagem lateral ${tema} ${width}`);
    assert.equal(await avaliar('(()=>{const e=document.querySelector(".table-scroll");return e.scrollWidth<=e.clientWidth;})()'), true, `tabela sem rolagem interna ${tema} ${width}`);
    if (process.env.PREVIEW_DIR) { await mkdir(process.env.PREVIEW_DIR, { recursive: true }); await writeFile(`${process.env.PREVIEW_DIR}/rf32-${tema}-${width}.png`, Buffer.from((await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })).data, 'base64')); }
    await avaliar('document.fonts.ready'); await avaliar('new Promise(r=>setTimeout(r,200))');
    for (const seletor of ['main h1', 'main header p', 'main dl dd > span:last-child', 'main tbody th', 'main tbody td', 'main time']) {
      const c = await contrasteTexto(avaliar, seletor); assert.ok(c >= 4.5, `contraste ${c.toFixed(2)} em ${seletor} ${tema} ${width}`);
    }
  }
  const texto = await avaliar('document.querySelector("main").innerText');
  // AC32-02: ordem alfabética, sem ranking.
  assert.deepEqual(await avaliar('[...document.querySelectorAll("main tbody th")].map(t=>t.textContent)'), ['Departamento de Estatística', 'Departamento de Zoologia', 'Faculdade do Gama - Campus Universitário do Gama com nome institucional longo']);
  assert.doesNotMatch(texto, /ranking|melhor|pior|1º/i);
  // AC32-03: percentual, contagem de quem atingiu N e data da atualização.
  assert.match(texto, /12 de 57 professores \(21,1%\)/);
  assert.match(texto, /9 de 130 disciplinas \(6,9%\)/);
  assert.match(texto, /pelo menos 3 avaliações/);
  assert.match(texto, /Atualizado em 03\/12\/2026/);
  assert.match(texto, /Sem disciplinas no catálogo/);
  // AC32-04: tabela de texto com cabeçalhos; a barra é decorativa.
  assert.equal(await avaliar('document.querySelectorAll("main th[scope=col]").length'), 3);
  assert.equal(await avaliar('[...document.querySelectorAll("main dl [aria-hidden=true]")].length'), 2);
  // AC32-01 e AC32-05: nenhum critério e nenhuma contagem de quem ficou abaixo do mínimo.
  assert.doesNotMatch(texto, /didática|recomenda\b|abaixo do mínimo|sem avaliações suficientes/i);
  // Falha da API mostra aviso, não quebra a página.
  falhar = true; await navegar('/cobertura');
  assert.match(await avaliar('document.querySelector("main [role=status]")?.textContent ?? ""'), /Não foi possível carregar a cobertura/);
  // O rodapé leva à página.
  assert.equal(await avaliar('!!document.querySelector("footer a[href=\'/cobertura\']")'), true);
  console.log('RF32 UI: 320/390/768/1440 px nos temas claro e escuro, contraste AA, ordem alfabética, percentuais, data, tabela textual, sem critérios nem contagem abaixo do mínimo e falha da API aprovados.');
} });
