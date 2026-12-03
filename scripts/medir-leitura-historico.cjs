#!/usr/bin/env node
/*
 * Estudo #310: mede a leitura de históricos do SIGAA com o leitor do CalculaIRA.
 *
 * Uso: node scripts/medir-leitura-historico.cjs <pasta do CalculaIRA> <historico.pdf> [...]
 *
 * Roda só local, sem rede. Imprime contagens, comparações sim/não e avisos do leitor.
 * Não imprime nome, matrícula, CPF, disciplinas nem valores de IRA/MP.
 */
'use strict';
const path = require('path');
const fs = require('fs');

const [calculaIra, ...arquivos] = process.argv.slice(2);
if (!calculaIra || !arquivos.length) {
    console.error('Uso: node scripts/medir-leitura-historico.cjs <pasta do CalculaIRA> <historico.pdf> [...]');
    process.exit(2);
}

// Stubs mínimos: o PDF.js do CalculaIRA é um script de navegador; aqui só usamos getTextContent().
globalThis.DOMMatrix = class { constructor() { Object.assign(this, { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 }); } };
globalThis.Path2D = class {};
globalThis.ImageData = class {};
const vendor = nome => path.join(calculaIra, 'vendor', nome);
const url = nome => 'file:///' + vendor(nome).split(path.sep).join('/');
globalThis.document = { currentScript: { src: '' } };
for (const nome of ['pdf.worker.js', 'pdf.js']) {
    globalThis.document.currentScript.src = url(nome);
    (0, eval)(fs.readFileSync(vendor(nome), 'utf8'));
}
globalThis.IRACalculator = require(path.join(calculaIra, 'calculator.js'));
const leitor = require(path.join(calculaIra, 'pdf-import.js'));

const iguais = (a, b) => a != null && b != null && Math.abs(a - b) < 0.00051;

(async () => {
    for (const arquivo of arquivos) {
        const inicio = Date.now();
        const tarefa = globalThis.pdfjsLib.getDocument({
            data: new Uint8Array(fs.readFileSync(arquivo)), isEvalSupported: false, useSystemFonts: true, verbosity: 0
        });
        const pdf = await tarefa.promise;
        const paginas = [];
        for (let i = 1; i <= pdf.numPages; i++) {
            const conteudo = await (await pdf.getPage(i)).getTextContent();
            paginas.push(conteudo.items.filter(item => item.str?.trim()).map(item => ({
                text: item.str, x: item.transform[4], y: item.transform[5], width: item.width, height: item.height
            })));
        }
        await tarefa.destroy();
        const r = leitor.parse(paginas);
        const c = globalThis.IRACalculator.calculate(r.rows);
        const docentes = paginas.flat().filter(item => /^(Dr\.|Dra\.|MSc\.|Prof\.|Esp\.)/.test(item.text.trim())).length;
        const periodos = new Set(paginas.flat().map(item => /^\d{4}\.(\d)$/.exec(item.text.trim())?.[1]).filter(Boolean));
        console.log(JSON.stringify({
            arquivo: path.basename(arquivo).replace(/\d{6,}/g, '<n>'),
            ms: Date.now() - inicio,
            paginas: paginas.length,
            linhas_candidatas: r.candidates,
            importadas: r.rows.length,
            ignoradas: r.ignored,
            itens_com_titulo_docente: docentes,
            sufixos_de_periodo: [...periodos].sort(),
            ira_igual_oficial: iguais(c.ira, r.official.ira),
            mp_igual_oficial: iguais(c.mp, r.official.mp),
            integralizacao_lida: Boolean(r.progress),
            avisos: r.warnings
        }, null, 2));
    }
})().catch(erro => { console.error('ERRO:', erro.message); process.exit(1); });
