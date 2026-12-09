"use client";

import Link from "next/link";
import CriteriosAvaliacao from "@/components/criterios-avaliacao";
import Icone from "@/components/icone";
import MeusComentarios from "@/components/meus-comentarios";
import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { criarEntradaAvaliacao, mensagemErroAvaliacao, REMOVER_SEMESTRE, rotuloSemestre } from "@/lib/avaliacao-formulario";
import { consultarSessao, EVENTO_SESSAO_ALTERADA } from "@/lib/services/auth";
import { enviarAvaliacaoComComentario } from "@/lib/services/avaliacoes";
import { consultarMeusComentarios, retirarComentario } from "@/lib/services/comentarios";
import { ApiError } from "@/lib/services/http-error";
import type { ComentarioDoAutor } from "@/lib/types/comentario";
import ResultadoAvaliacao, { type ContextoResultado } from "./resultado-avaliacao";

type Consulta = { estado: "carregando" | "negado" | "erro" | "pronto"; itens: ComentarioDoAutor[] };
type Acesso = "carregando" | "erro" | "visitante" | "pendente" | "confirmado";
const ORIENTACAO_ACESSO: Record<Acesso, string> = {
  carregando: "Verificando seu acesso à avaliação…",
  erro: "Não foi possível verificar seu acesso agora. Isso não significa que você saiu da conta. Tente verificar novamente.",
  visitante: "Entre na sua conta para enviar a avaliação. É necessário confirmar seu e-mail institucional.",
  pendente: "Você está conectado, mas precisa confirmar seu e-mail institucional pelo link enviado no cadastro antes de avaliar.",
  confirmado: "Você está conectado e seu e-mail está confirmado. Já pode enviar sua avaliação.",
};

/** RF30: semestre cursado, opcional. Só entra em agregados; nunca aparece junto da avaliação. */
function CampoSemestre({ semestres, disabled, onChange }: { semestres: string[] | null; disabled: boolean; onChange: () => void }) {
  return <div className="glass flex min-w-0 flex-col gap-3 rounded-2xl! p-3 sm:p-6">
    <label htmlFor="campo-semestre" className="flex items-start gap-3"><span className="form-step" aria-hidden="true">03</span><span className="text-xl font-medium sm:text-2xl">Semestre em que cursou (opcional)</span></label>
    {semestres?.length ? <>
      <select id="campo-semestre" name="semestre" defaultValue="" disabled={disabled} onChange={onChange} aria-describedby="orientacao-semestre" className="field">
        <option value="">Não informar agora</option>
        {semestres.map((semestre) => <option key={semestre} value={semestre}>{rotuloSemestre(semestre)}</option>)}
        <option value={REMOVER_SEMESTRE}>Remover o semestre informado antes</option>
      </select>
      <span id="orientacao-semestre" className="text-sm leading-relaxed text-(--muted)">Os semestres listados são os que têm turma deste professor nesta disciplina. O semestre aparece só no gráfico de recomendação por semestre, nunca junto da sua avaliação. Se você já avaliou, “Não informar agora” mantém o semestre enviado antes.</span>
    </> : <p className="text-sm leading-relaxed text-(--muted)">{semestres === null
      ? "Não foi possível carregar os semestres agora. Você pode enviar a avaliação sem semestre e informá-lo depois."
      : "Não há turma deste professor nesta disciplina na base importada. A avaliação segue sem semestre."}</p>}
  </div>;
}

export default function AvaliacaoForm({ professorId, disciplinaId, retornoHref, contextoResultado, semestres }: {
  professorId: string; disciplinaId: string; retornoHref: string; contextoResultado: ContextoResultado; semestres: string[] | null;
}) {
  const enviandoRef = useRef(false);
  const geracaoSessao = useRef(0);
  const consultaRef = useRef<AbortController | null>(null);
  const escritaRef = useRef<AbortController | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [precisaEntrar, setPrecisaEntrar] = useState(false);
  const [sucesso, setSucesso] = useState(false);
  const [avisoComentario, setAvisoComentario] = useState<string | null>(null);
  const [texto, setTexto] = useState("");
  const [consulta, setConsulta] = useState<Consulta>({ estado: "carregando", itens: [] });
  const [acesso, setAcesso] = useState<Acesso>("carregando");
  const [confirmarRetirada, setConfirmarRetirada] = useState<string | null>(null);
  const [resultadoRetirada, setResultadoRetirada] = useState<string | null>(null);
  const resultadoRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (sucesso) {
      const resultado = resultadoRef.current?.querySelector<HTMLElement>("section");
      resultado?.focus({ preventScroll: true });
      resultado?.scrollIntoView({ block: "nearest", behavior: "instant" });
    }
  }, [sucesso]);

  const carregar = useCallback(async () => {
    consultaRef.current?.abort();
    const controlador = new AbortController();
    consultaRef.current = controlador;
    setAcesso("carregando");
    let sessaoAutenticada = false;
    try {
      const sessao = await consultarSessao();
      if (controlador.signal.aborted) return;
      if (!sessao.autenticado) {
        setAcesso("visitante");
        setConsulta({ estado: "negado", itens: [] });
        return;
      }
      sessaoAutenticada = true;
      // O contrato existente de /comentarios/meu exige e-mail confirmado;
      // apenas seu 403, após sessão válida, indica confirmação pendente.
      const itens = await consultarMeusComentarios(controlador.signal, { professorId, disciplinaId });
      if (!controlador.signal.aborted) {
        setAcesso("confirmado");
        setConsulta({ estado: "pronto", itens });
      }
    } catch (falha) {
      if (controlador.signal.aborted) return;
      const negado = sessaoAutenticada && falha instanceof ApiError && [401, 403].includes(falha.status);
      setAcesso(negado ? (falha.status === 403 ? "pendente" : "visitante") : "erro");
      setConsulta({ estado: negado ? "negado" : "erro", itens: [] });
    }
  }, [professorId, disciplinaId]);

  useEffect(() => {
    const limpar = () => {
      ++geracaoSessao.current;
      consultaRef.current?.abort();
      escritaRef.current?.abort();
      enviandoRef.current = false;
      setEnviando(false);
      setConsulta({ estado: "carregando", itens: [] });
      setAcesso("carregando");
      setConfirmarRetirada(null);
      setResultadoRetirada(null);
      setSucesso(false);
      setAvisoComentario(null);
      setErro(null);
      setPrecisaEntrar(false);
    };
    const atualizarSessao = () => { limpar(); void carregar(); };
    const visibilidade = () => {
      if (document.visibilityState === "hidden") limpar();
      else atualizarSessao();
    };
    // Adia a consulta inicial até após o commit e cancela a montagem descartada pelo StrictMode.
    const inicio = window.setTimeout(() => void carregar(), 0);
    window.addEventListener(EVENTO_SESSAO_ALTERADA, atualizarSessao);
    window.addEventListener("focus", atualizarSessao);
    document.addEventListener("visibilitychange", visibilidade);
    const invalidar = () => { ++geracaoSessao.current; };
    return () => {
      window.clearTimeout(inicio);
      invalidar();
      consultaRef.current?.abort();
      escritaRef.current?.abort();
      window.removeEventListener(EVENTO_SESSAO_ALTERADA, atualizarSessao);
      window.removeEventListener("focus", atualizarSessao);
      document.removeEventListener("visibilitychange", visibilidade);
    };
  }, [carregar]);

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    if (enviandoRef.current) return;
    setErro(null); setSucesso(false); setAvisoComentario(null); setPrecisaEntrar(false);
    let dados;
    try {
      dados = criarEntradaAvaliacao(new FormData(evento.currentTarget), professorId, disciplinaId);
      if (texto !== "") dados.comentario = texto;
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Revise as opções da avaliação.");
      return;
    }
    enviandoRef.current = true; setEnviando(true);
    const geracao = geracaoSessao.current;
    const controlador = new AbortController();
    escritaRef.current = controlador;
    try {
      const sessao = await consultarSessao();
      if (controlador.signal.aborted) return;
      if (!sessao.autenticado) throw new ApiError("É necessário autenticar-se para registrar uma avaliação.", 401);
      const resposta = await enviarAvaliacaoComComentario(dados, controlador.signal);
      if (geracao !== geracaoSessao.current || controlador.signal.aborted) return;
      setSucesso(true);
      setAvisoComentario(resposta.comentario_erro
        ? "Seus critérios foram salvos, mas o comentário não foi enviado: informe de 1 a 500 caracteres, sem contar espaços no início e no fim. O texto anterior foi mantido."
        : dados.comentario ? resposta.comentario_estado === "PUBLICADO"
          ? "Seu comentário foi publicado após a triagem automática."
          : "Seu novo texto foi enviado para aprovação humana. Ele ainda não está público; a versão anterior mantém seu estado." : null);
      if (!resposta.comentario_erro && dados.comentario) setTexto("");
      setConsulta({ estado: "carregando", itens: [] });
      await carregar();
    } catch (falha) {
      if (geracao !== geracaoSessao.current || controlador.signal.aborted) return;
      setPrecisaEntrar(falha instanceof ApiError && falha.status === 401);
      setErro(mensagemErroAvaliacao(falha));
      if (falha instanceof ApiError && [401, 403].includes(falha.status)) {
        consultaRef.current?.abort(); setConsulta({ estado: "negado", itens: [] });
        setAcesso(falha.status === 403 ? "pendente" : "visitante");
      }
    } finally {
      if (geracao === geracaoSessao.current) { enviandoRef.current = false; setEnviando(false); }
    }
  }

  async function retirar(id: string) {
    if (enviandoRef.current) return;
    enviandoRef.current = true; setEnviando(true); setResultadoRetirada(null);
    const geracao = geracaoSessao.current;
    const controlador = new AbortController(); escritaRef.current = controlador;
    try {
      await retirarComentario(id, controlador.signal);
      if (geracao !== geracaoSessao.current || controlador.signal.aborted) return;
      setConfirmarRetirada(null);
      setResultadoRetirada("Comentário retirado. Eventual substituto pendente também foi cancelado; seus critérios foram preservados.");
      await carregar();
    } catch {
      if (geracao !== geracaoSessao.current || controlador.signal.aborted) return;
      setResultadoRetirada("Não foi possível confirmar a retirada. Atualize seus comentários antes de tentar novamente.");
      await carregar();
    } finally {
      if (geracao === geracaoSessao.current) { enviandoRef.current = false; setEnviando(false); }
    }
  }

  return (
    <div className="flex min-w-0 flex-col gap-6">
      {sucesso && <div ref={resultadoRef}><ResultadoAvaliacao contexto={contextoResultado} avisoComentario={avisoComentario} aoRevisar={() => {
        setSucesso(false);
        window.requestAnimationFrame(() => document.querySelector<HTMLInputElement>("main [name=didatica]:checked")?.focus());
      }} /></div>}
      <form onSubmit={enviar} hidden={sucesso} className={sucesso ? "hidden" : "flex min-w-0 flex-col gap-5"} aria-busy={enviando}>
        <div className="note flex-col items-start sm:flex-row sm:items-center sm:justify-between" aria-live="polite" data-testid="acesso-avaliacao">
          <p className="flex gap-3 text-sm leading-relaxed" role="status"><Icone nome="shield" />{ORIENTACAO_ACESSO[acesso]}</p>
          {acesso === "visitante" && <Link href={`/login?returnTo=${encodeURIComponent(retornoHref)}`} className="button shrink-0">Entrar para avaliar</Link>}
          {(acesso === "pendente" || acesso === "erro") && <button type="button" className="button shrink-0" onClick={() => void carregar()}>{acesso === "pendente" ? "Já confirmei, verificar novamente" : "Verificar acesso novamente"}</button>}
        </div>
        <CriteriosAvaliacao rotulosExplicitos disabled={enviando} onChange={() => { setSucesso(false); setErro(null); }} />
        <CampoSemestre semestres={semestres} disabled={enviando} onChange={() => { setSucesso(false); setErro(null); }} />
        <label className="glass flex min-w-0 flex-col gap-3 rounded-2xl! p-3 sm:p-6">
          <span className="flex items-start gap-3"><span className="form-step" aria-hidden="true">04</span><span className="text-xl font-medium sm:text-2xl">Novo comentário ou substituto (opcional)</span></span>
          <textarea name="comentario" value={texto} disabled={enviando} rows={5} aria-describedby="orientacao-comentario" onChange={(e) => { setTexto(e.target.value); setSucesso(false); setAvisoComentario(null); }} className="field" />
          <span id="orientacao-comentario" className="text-sm leading-relaxed text-(--muted)">De 1 a 500 caracteres após remover espaços nas extremidades. Críticas acadêmicas são permitidas; não publique ofensas, ameaças, discriminação, dados pessoais ou spam. Textos novos passam pela triagem de moderação. Podem ser publicados automaticamente ou ficar pendentes para revisão humana. Deixe vazio para manter o comentário existente. Para retirar, use a ação explícita abaixo.</span>
        </label>
        <div className="flex flex-col items-stretch justify-between gap-4 sm:flex-row sm:items-center">
          <p className="flex gap-2 text-sm text-(--muted)"><Icone nome="shield" pequeno />Suas respostas aparecem apenas de forma agregada.</p>
          <button type="submit" disabled={enviando} className="button primary">{enviando ? "Enviando…" : "Enviar avaliação"}{!enviando && <Icone nome="arrow-right" pequeno />}</button>
        </div>
        <div aria-live="polite" aria-atomic="true">
          {avisoComentario && !sucesso && <p role="status" className="mt-2 text-sm">{avisoComentario}</p>}
          {erro && <div role="alert" className="status-box error"><p>{erro}</p>{precisaEntrar && <Link href={`/login?returnTo=${encodeURIComponent(retornoHref)}`} target="_blank" rel="noopener noreferrer" className="link mt-2 inline-block">Entrar na conta (nova aba)</Link>}</div>}
        </div>
      </form>
      {consulta.estado === "carregando" && <p role="status">Carregando seus comentários…</p>}
      {consulta.estado === "pronto" && <MeusComentarios comentarios={consulta.itens} aoRetirar={setConfirmarRetirada} disabled={enviando} />}
      {consulta.estado === "erro" && <p role="alert">Não foi possível carregar seus comentários agora. <button type="button" onClick={() => void carregar()} className="link">Tentar novamente</button></p>}
      {confirmarRetirada && consulta.estado === "pronto" && <div role="group" aria-label="Confirmar retirada" className="note block! text-sm">
        <p>A retirada remove o texto público e cancela eventual substituto pendente, preservando os critérios. Deseja continuar?</p>
        <button type="button" disabled={enviando} onClick={() => void retirar(confirmarRetirada)} className="button mr-3 mt-3">Confirmar retirada</button>
        <button type="button" disabled={enviando} onClick={() => setConfirmarRetirada(null)} className="button ghost mt-3">Cancelar retirada</button>
      </div>}
      {resultadoRetirada && <p role="status">{resultadoRetirada}</p>}
    </div>
  );
}
