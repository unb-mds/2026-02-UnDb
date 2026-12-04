import Link from "next/link";
import { clienteOriginal } from "@/lib/consultas-publicas";
import { descreverIndicador, formatarAtualizacao, formatarPercentual, type IndicadorCobertura, type PainelCobertura } from "@/lib/cobertura";
import { metadadosPagina } from "@/lib/seo";
import { obterCobertura } from "@/lib/services/cobertura";

export const metadata = metadadosPagina(
  "Cobertura da base | UnDb",
  "Quantos professores e disciplinas da UnB já têm avaliações suficientes no UnDb, por unidade acadêmica e no total.",
  "/cobertura",
);

function Total({ titulo, indicador, singular, plural }: { titulo: string; indicador: IndicadorCobertura; singular: string; plural: string }) {
  const largura = indicador.percentual ?? 0;
  return <div className="flex min-w-0 flex-col gap-3 rounded-2xl border border-(--border) bg-(--panel) p-6">
    <dt className="text-sm text-(--muted)">{titulo}</dt>
    <dd className="flex flex-col gap-3">
      <span className="text-4xl font-semibold tracking-tight">{formatarPercentual(indicador.percentual)}</span>
      {/* Barra neutra e decorativa; o texto abaixo é o equivalente completo (AC32-04). */}
      <span aria-hidden="true" className="block h-2 overflow-hidden rounded-full bg-(--raised)"><span className="block h-full rounded-full bg-accent" style={{ width: `${largura}%` }} /></span>
      <span className="text-sm text-(--ink-soft)">{descreverIndicador(indicador, singular, plural)}</span>
    </dd>
  </div>;
}

function Conteudo({ painel }: { painel: PainelCobertura }) {
  return <>
    <p className="text-sm text-(--muted)">Atualizado em <time dateTime={painel.atualizadoEm.toISOString()}>{formatarAtualizacao(painel.atualizadoEm)}</time>.</p>
    <dl className="grid gap-4 sm:grid-cols-2">
      <Total titulo="Professores com avaliações suficientes" indicador={painel.professores} singular="professor" plural="professores" />
      <Total titulo="Disciplinas com avaliações suficientes" indicador={painel.disciplinas} singular="disciplina" plural="disciplinas" />
    </dl>
    <section aria-labelledby="unidades-titulo" className="flex min-w-0 flex-col gap-4">
      <div><h2 id="unidades-titulo" className="section-title">Por unidade acadêmica</h2><p className="lead mt-2">Em ordem alfabética. A ordem não compara unidades nem indica qualidade.</p></div>
      {painel.unidades.length === 0 ? <p className="rounded-2xl border border-(--border) p-5 text-sm text-(--muted)">O catálogo ainda não tem unidades importadas.</p> :
        // Abaixo de sm cada linha vira um bloco empilhado, com rótulos visíveis, sem rolagem lateral (RNF08).
        <div className="table-scroll"><table className="min-w-0! max-sm:block">
          <caption className="sr-only">Professores e disciplinas com pelo menos {painel.minimoAvaliacoes} avaliações, por unidade acadêmica</caption>
          <thead className="max-sm:sr-only"><tr><th scope="col">Unidade</th><th scope="col">Professores</th><th scope="col">Disciplinas</th></tr></thead>
          <tbody className="max-sm:block">{painel.unidades.map(u => <tr key={u.codigo} className="max-sm:block max-sm:border-b max-sm:border-(--border) max-sm:py-3 max-sm:last:border-b-0">
            <th scope="row" className="min-w-0! [overflow-wrap:anywhere] max-sm:block max-sm:border-0! max-sm:py-1!">{u.nome}</th>
            <td className="max-sm:block max-sm:border-0! max-sm:py-1! max-sm:text-(--ink-soft)"><span className="sm:hidden">Professores: </span>{descreverIndicador(u.professores, "professor", "professores")}</td>
            <td className="max-sm:block max-sm:border-0! max-sm:py-1! max-sm:text-(--ink-soft)"><span className="sm:hidden">Disciplinas: </span>{descreverIndicador(u.disciplinas, "disciplina", "disciplinas")}</td>
          </tr>)}</tbody>
        </table></div>}
    </section>
  </>;
}

export default async function CoberturaPage() {
  let painel: PainelCobertura | null = null;
  try { painel = await obterCobertura(await clienteOriginal()); } catch { painel = null; }
  const minimo = painel?.minimoAvaliacoes ?? 3;
  return <main className="flex flex-1 flex-col">
    <div className="container flex flex-col gap-8 py-12 sm:py-16">
      <header className="flex max-w-3xl flex-col gap-4">
        <span className="kicker">Transparência</span>
        <h1 className="text-4xl leading-tight font-semibold tracking-tight sm:text-5xl">Cobertura da base</h1>
        <p className="lead">Quantos professores e disciplinas do catálogo já têm pelo menos {minimo} avaliações, o mínimo para mostrar os critérios. Cada avaliação nova ajuda a próxima turma a escolher.</p>
        <p className="text-sm leading-relaxed text-(--ink-soft)">O painel mostra só totais. Não mostra critérios, nota nem quem avaliou, e não lista professores ou disciplinas. <Link href="/sobre#metodologia" className="link">Como os resultados são calculados</Link>.</p>
      </header>
      {painel ? <Conteudo painel={painel} /> : <p role="status" className="rounded-2xl border border-(--border) p-5 text-sm text-(--muted)">Não foi possível carregar a cobertura agora. Tente novamente em alguns minutos.</p>}
      <p><Link href="/professores" className="button primary">Avaliar um professor</Link></p>
    </div>
  </main>;
}
