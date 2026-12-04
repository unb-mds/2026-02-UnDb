// RF34: atalho "Reportar dado incorreto" com API sintética; RF25 real é testado no backend.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { mkdir, writeFile } from 'node:fs/promises';
import { comNavegador } from './browser-session.mjs';
import { contrasteTexto } from './browser-contrast.mjs';
const pid='11111111-1111-4111-8111-111111111111', did='22222222-2222-4222-8222-222222222222';
const professor={id:pid,nome:'Professor de teste',departamento:'CIC',siape:null,identidade_confirmada:true};
const disciplina={id:did,nome:'Algoritmos de teste',codigo:'CIC0001',departamento:'CIC',creditos:null,identificador_externo:null};
const envios=[];
const fixture=createServer(async(req,res)=>{
 const url=new URL(req.url,'http://localhost');
 res.setHeader('Content-Type','application/json');res.setHeader('Access-Control-Allow-Origin','http://localhost:3100');res.setHeader('Access-Control-Allow-Credentials','true');
 res.setHeader('Access-Control-Allow-Headers','Content-Type');res.setHeader('Access-Control-Allow-Methods','GET,POST,OPTIONS');
 if(req.method==='OPTIONS')return res.writeHead(204).end();
 let body='';for await(const c of req)body+=c;
 const send=(s,b)=>res.writeHead(s).end(JSON.stringify(b));
 if(url.pathname==='/api/professores')return send(200,[professor]);
 if(url.pathname==='/api/disciplinas')return send(200,[disciplina]);
 if(url.pathname===`/api/professores/${pid}`)return send(200,professor);
 if(url.pathname===`/api/professores/${pid}/disciplinas`)return send(200,[disciplina]);
 if(url.pathname===`/api/disciplinas/${did}`)return send(200,disciplina);
 if(url.pathname===`/api/disciplinas/${did}/turmas`)return send(200,[]);
 if(url.pathname===`/api/disciplinas/${did}/professores`)return send(200,{disciplina,professores:[]});
 if(url.pathname===`/api/professores/${pid}/disciplinas/${did}`)return send(200,{professor_id:pid,disciplina_id:did,professor,disciplina,total_avaliacoes:0,dados_suficientes:false});
 if(url.pathname.endsWith('/comentarios')||url.pathname==='/api/agradecimentos')return send(200,[]);
 if(url.pathname==='/api/auth/sessao')return send(200,{autenticado:false});
 if(url.pathname==='/api/solicitacoes/disponibilidade')return send(200,{ativo:true});
 if(url.pathname==='/api/solicitacoes'&&req.method==='POST'){envios.push(JSON.parse(body));return send(200,{protocolo:'33333333-3333-4333-8333-333333333333',chave:'k'.repeat(43),recebido_em:'2026-12-02T12:00:00Z'});}
 return send(404,{detail:'Não encontrado'});
});
const paginas=[
 [`/professores/${pid}`,`Professor Professor de teste (ID ${pid}) — /professores/${pid}`],
 [`/disciplinas/${did}`,`Disciplina CIC0001 — Algoritmos de teste (ID ${did}) — /disciplinas/${did}`],
 [`/professores/${pid}/disciplinas/${did}`,`Turma de Professor de teste em CIC0001 — Algoritmos de teste (professor ${pid}, disciplina ${did}) — /professores/${pid}/disciplinas/${did}`],
];
await comNavegador({fixture,executar:async({cdp,avaliar,aguardar})=>{
 const navegar=async path=>{await cdp('Page.navigate',{url:'http://localhost:3100'+path});await aguardar(()=>avaliar(`location.pathname===${JSON.stringify(path)} && !!document.querySelector('main h1')`),path);};
 const atalho='[...document.querySelectorAll("main a")].find(a=>a.textContent.includes("Reportar dado incorreto"))';
 const tecla=async(key,code,windowsVirtualKeyCode)=>{await cdp('Input.dispatchKeyEvent',{type:'keyDown',key,code,windowsVirtualKeyCode});await cdp('Input.dispatchKeyEvent',{type:'keyUp',key,code,windowsVirtualKeyCode});};
 const seletorLink='main a[href^="/contato?"]', seletorTexto='main p:has(> a[href^="/contato?"])';
 for(const tema of ['dark','light'])for(const width of [320,390,768,1440]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<768});
  for(const [path,alvo] of paginas){
   await navegar(path);
   const classe=tema==='light'?'light':'dark';
   if(await avaliar(`!document.documentElement.classList.contains(${JSON.stringify(classe)})`)){
    await avaliar(`localStorage.setItem('undb-tema',${JSON.stringify(tema==='light'?'claro':'escuro')})`);await navegar(path);
   }
   assert.equal(await avaliar(`document.documentElement.classList.contains(${JSON.stringify(classe)})`),true,`tema ${tema} aplicado`);
   try{await aguardar(()=>avaliar(`!!${atalho}`),'atalho');}catch(e){throw new Error(`atalho ausente ${path} ${tema} ${width}: `+await avaliar('location.href+" | "+document.querySelector("main")?.innerText.slice(0,300)'));}
   assert.equal(await avaliar('document.documentElement.scrollWidth <= innerWidth'),true,`sem rolagem lateral ${path} ${width}`);
   if(process.env.PREVIEW_DIR){await mkdir(process.env.PREVIEW_DIR,{recursive:true});await writeFile(`${process.env.PREVIEW_DIR}/rf34-${tema}-${path.split('/').filter(Boolean).length}-${width}.png`,Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));}
   // RNF08: contraste AA do atalho e do texto ao redor, nos dois temas.
   await avaliar('document.fonts.ready');await avaliar('new Promise(r=>setTimeout(r,200))');
   for(const seletor of [seletorLink,seletorTexto]){const c=await contrasteTexto(avaliar,seletor);assert.ok(c>=4.5,`contraste ${c.toFixed(2)} em ${seletor} ${path} ${tema} ${width}`);}
   if(tema==='light'&&width===1440){
    // RNF08: alcançável por Tab, foco visível e acionável por Enter.
    await avaliar('document.activeElement?.blur();scrollTo(0,0)');
    for(let i=0;i<60&&!(await avaliar(`document.activeElement?.matches(${JSON.stringify(seletorLink)})`));i++)await tecla('Tab','Tab',9);
    assert.equal(await avaliar(`document.activeElement?.matches(${JSON.stringify(seletorLink)})`),true,'atalho alcançável por Tab '+path);
    assert.equal(await avaliar('document.activeElement.matches(":focus-visible")'),true,'foco visível '+path);
    assert.equal(await avaliar('(()=>{const e=getComputedStyle(document.activeElement);return (e.outlineStyle!=="none"&&parseFloat(e.outlineWidth)>0)||e.boxShadow!=="none";})()'),true,'indicador de foco '+path);
    await tecla('Enter','Enter',13);
    await aguardar(()=>avaliar('location.pathname==="/contato" && !!document.querySelector("[name=alvo]")'),'contato por teclado '+path);
    assert.equal(await avaliar('document.querySelector("[name=alvo]").value'),alvo);
    continue;
   }
   if(width!==390||tema!=='dark')continue;
   // AC34-01: o atalho abre o formulário do RF25 com categoria e referência preenchidas.
   await avaliar(`${atalho}.click()`);
   await aguardar(()=>avaliar('location.pathname==="/contato" && !!document.querySelector("[name=alvo]")'),'contato '+path);
   assert.equal(await avaliar('document.querySelector("[name=categoria]").value'),'DADO_INCORRETO');
   assert.equal(await avaliar('document.querySelector("[name=alvo]").value'),alvo);
   assert.equal(await avaliar('document.querySelector("[name=descricao]").value'),'','descrição fica a cargo de quem reporta');
  }
 }
 // AC34-01 editável; AC34-02 sem login e com protocolo; AC34-04 mesmos campos do RF25.
 await navegar(paginas[1][0]);await aguardar(()=>avaliar(`!!${atalho}`),'atalho');await avaliar(`${atalho}.click()`);
 await aguardar(()=>avaliar('location.pathname==="/contato" && !!document.querySelector("[name=alvo]")'),'contato');
 await avaliar(`const set=(n,v)=>{const i=document.querySelector('[name='+n+']');const p=i.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:i.tagName==='SELECT'?HTMLSelectElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(p,'value').set.call(i,v);i.dispatchEvent(new Event(i.tagName==='SELECT'?'change':'input',{bubbles:true}));};
  set('categoria','OUTRA');set('alvo','Alvo editado pela pessoa');set('descricao','O código exibido não corresponde ao SIGAA.');set('evidencia','Contexto sintético.');`);
 await avaliar('document.querySelector("main form").requestSubmit()');
 await aguardar(()=>avaliar('document.querySelector("main").innerText.includes("Solicitação recebida")'),'recibo');
 assert.deepEqual(envios,[{categoria:'OUTRA',alvo:'Alvo editado pela pessoa',descricao:'O código exibido não corresponde ao SIGAA.',evidencia:'Contexto sintético.'}]);
 assert.ok(await avaliar('document.querySelector("main").innerText.includes("Protocolo")'));
 // Querystring desconhecida não injeta categoria nem campos extras.
 await cdp('Page.navigate',{url:'http://localhost:3100/contato?categoria=INVENTADA&email=x%40y'});
 await aguardar(()=>avaliar('!!document.querySelector("[name=alvo]")'),'contato sem pré-preenchimento');
 assert.equal(await avaliar('document.querySelector("[name=categoria]").value'),'DADO_INCORRETO','primeira opção padrão');
 assert.equal(await avaliar('document.querySelector("[name=alvo]").value'),'');
 assert.equal(await avaliar('!!document.querySelector("[name=email]")'),false);
 console.log('RF34 UI: atalho nas três páginas (320/390/768/1440, claro e escuro), contraste AA, teclado, pré-preenchimento editável, envio sem login e campos do RF25 aprovados.');
}});
