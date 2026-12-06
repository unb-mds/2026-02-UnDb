// RF30 (#323): gráfico e tabela de recomendação por semestre com API sintética;
// a regra de agregação é testada no backend.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { mkdir, writeFile } from 'node:fs/promises';
import { comNavegador } from './browser-session.mjs';
import { contrasteTexto } from './browser-contrast.mjs';

const professorId = '11111111-1111-4111-8111-111111111111';
const disciplinaId = '22222222-2222-4222-8222-222222222222';
const caminho = `/professores/${professorId}/disciplinas/${disciplinaId}`;
const professor = { id: professorId, nome: 'Professora de teste', departamento: 'CIC' };
const disciplina = { id: disciplinaId, codigo: 'CIC0001', nome: 'Disciplina de teste', departamento: 'CIC' };
let semestres = [
  { semestre: '2024.2', dados_suficientes: true, recomenda: 80, total_avaliacoes: 5 },
  { semestre: '2025.1', dados_suficientes: false },
  { semestre: '2025.2', dados_suficientes: true, recomenda: 33, total_avaliacoes: 3 },
  { semestre: '2026.1', dados_suficientes: true, recomenda: 67, total_avaliacoes: 6 },
];
let falhar = false;
const fixture = createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  res.setHeader('Content-Type', 'application/json'); res.setHeader('Access-Control-Allow-Origin', 'http://localhost:3100'); res.setHeader('Access-Control-Allow-Credentials', 'true');
  const send = (s, b) => res.writeHead(s).end(JSON.stringify(b));
  if (url.pathname === `/api${caminho}/recomendacao-por-semestre`) {
    return falhar ? send(500, { detail: 'erro' }) : send(200, { professor_id: professorId, disciplina_id: disciplinaId, minimo_avaliacoes: 3, semestres });
  }
  if (url.pathname === `/api${caminho}`) return send(200, { professor_id: professorId, disciplina_id: disciplinaId, professor, disciplina, total_avaliacoes: 14, dados_suficientes: true, didatica: 4.1, dificuldade: 'MEDIO', chamada: true, disponibiliza_material: true, qualidade_material: 'BOM', recomenda: 64 });
  if (url.pathname === `/api${caminho}/comentarios`) return send(200, []);
  if (url.pathname === `/api/disciplinas/${disciplinaId}/professores`) return send(200, { disciplina, professores: [] });
  if (url.pathname === '/api/auth/sessao') return send(200, { autenticado: false });
  return send(404, { detail: 'Não encontrado' });
});

await comNavegador({ fixture, executar: async ({ cdp, avaliar, aguardar }) => {
  const navegar = async () => { await cdp('Page.navigate', { url: 'http://localhost:3100' + caminho }); await aguardar(() => avaliar(`location.pathname===${JSON.stringify(caminho)} && !!document.querySelector('#semestres-titulo')`), caminho); };
  for (const tema of ['dark', 'light']) for (const width of [320, 390, 768, 1440]) {
    await cdp('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 768 });
    await navegar();
    const classe = tema === 'light' ? 'light' : 'dark';
    if (await avaliar(`!document.documentElement.classList.contains(${JSON.stringify(classe)})`)) {
      await avaliar(`localStorage.setItem('undb-tema',${JSON.stringify(tema === 'light' ? 'claro' : 'escuro')})`); await navegar();
    }
    assert.equal(await avaliar(`document.documentElement.classList.contains(${JSON.stringify(classe)})`), true, `tema ${tema}`);
    // AC30-07: sem rolagem lateral em 320 px nem dentro da tabela; gráfico cabe na largura.
    assert.equal(await avaliar('document.documentElement.scrollWidth <= innerWidth'), true, `sem rolagem lateral ${tema} ${width}`);
    assert.equal(await avaliar('(()=>{const e=document.querySelector("[data-testid=tabela-semestre]").parentElement;return e.scrollWidth<=e.clientWidth;})()'), true, `tabela sem rolagem ${tema} ${width}`);
    assert.equal(await avaliar('(()=>{const s=document.querySelector("[data-testid=grafico-semestre]").getBoundingClientRect();return s.right<=innerWidth && s.width>0;})()'), true, `gráfico cabe ${tema} ${width}`);
    if (process.env.PREVIEW_DIR) { await mkdir(process.env.PREVIEW_DIR, { recursive: true }); const clip = await avaliar('(()=>{const r=document.querySelector("#semestres-titulo").closest("section").getBoundingClientRect();return {x:0,y:r.top+scrollY,width:innerWidth,height:r.height,scale:1};})()'); await writeFile(`${process.env.PREVIEW_DIR}/rf30-${tema}-${width}.png`, Buffer.from((await cdp('Page.captureScreenshot', { format: 'png', clip, captureBeyondViewport: true })).data, 'base64')); }
    await avaliar('document.fonts.ready'); await avaliar('new Promise(r=>setTimeout(r,200))');
    for (const seletor of ['#semestres-titulo', '#semestres-titulo + p', '[data-testid=tabela-semestre] tbody th', '[data-testid=tabela-semestre] tbody td']) {
      const c = await contrasteTexto(avaliar, seletor); assert.ok(c >= 4.5, `contraste ${c.toFixed(2)} em ${seletor} ${tema} ${width}`);
    }
  }
  // AC30-07: tabela de texto com cabeçalhos, em ordem cronológica; o gráfico é decorativo.
  const linhas = await avaliar('[...document.querySelectorAll("[data-testid=tabela-semestre] tbody tr")].map(t=>[t.querySelector("th").textContent, t.querySelector("td").textContent.replace(/^Recomendação: /,"")])');
  assert.deepEqual(linhas, [
    ['2º semestre de 2024', '80% recomendam, com base em 5 avaliações'],
    ['1º semestre de 2025', 'Dados insuficientes (mínimo de 3 avaliações)'],
    ['2º semestre de 2025', '33% recomendam, com base em 3 avaliações'],
    ['1º semestre de 2026', '67% recomendam, com base em 6 avaliações'],
  ]);
  assert.equal(await avaliar('document.querySelectorAll("[data-testid=tabela-semestre] th[scope=col]").length'), 2);
  assert.equal(await avaliar('document.querySelector("[data-testid=grafico-semestre]").getAttribute("aria-hidden")'), 'true');
  // AC30-06: uma única medida, uma única cor neutra; nenhum ranking ou ícone de valor.
  const cores = await avaliar('[...new Set([...document.querySelectorAll("[data-testid=grafico-semestre] polyline, [data-testid=grafico-semestre] circle")].map(e=>e.getAttribute("stroke")??e.getAttribute("fill")))]');
  assert.deepEqual(cores, ['var(--accent)']);
  assert.equal(await avaliar('document.querySelectorAll("[data-testid=grafico-semestre] polyline").length'), 2, 'insuficiente interrompe a linha');
  const secao = await avaliar('document.querySelector("#semestres-titulo").closest("section").innerText');
  assert.doesNotMatch(secao, /ranking|melhor|pior|nota geral/i);
  // Sem semestre com o mínimo: só a tabela, sem gráfico.
  semestres = [{ semestre: '2025.1', dados_suficientes: false }];
  await navegar();
  assert.equal(await avaliar('!!document.querySelector("[data-testid=grafico-semestre]")'), false);
  assert.match(await avaliar('document.querySelector("#semestres-titulo").closest("section").innerText'), /Ainda nenhum semestre tem o mínimo de 3/);
  // Falha da API mostra aviso e não derruba a página.
  falhar = true; await navegar();
  assert.match(await avaliar('document.querySelector("#semestres-titulo").closest("section").querySelector("[role=alert]")?.textContent ?? ""'), /Não foi possível carregar a recomendação por semestre/);
  console.log('RF30 UI: 320/390/768/1440 px nos temas claro e escuro, contraste AA, tabela textual cronológica, dados insuficientes sem valor, linha única sem cor de alerta e falha da API aprovados.');
} });
