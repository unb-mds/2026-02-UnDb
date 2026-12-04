import { metadadosPagina } from "@/lib/seo";
import { clienteOriginal, professorPublico } from "@/lib/consultas-publicas";
import { nomeUnidade } from "@/lib/unidade";
import { lerContextoBusca, urlBusca, type ParametrosBusca } from "@/lib/contexto-busca";
import Link from "next/link";
import { iniciaisProfessor } from "@/lib/iniciais";
import DisciplinasProfessor from "@/components/disciplinas-professor";
import { notFound } from "next/navigation";
import { identificadorValido } from "@/lib/identificador";
import { listarDisciplinasDoProfessor } from "@/lib/services/professores";
import Caminho from "@/components/caminho";
import ReportarDadoIncorreto from "@/components/reportar-dado-incorreto";

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const item = await professorPublico(id);
  return metadadosPagina(`${item.nome} — Professor da UnB | UnDb`, `Consulte as disciplinas lecionadas por ${item.nome} na UnB e acesse avaliações por disciplina, sem cadastro.`, `/professores/${item.id}`);
}

export default async function DetalheProfessorPage({
  params,
  searchParams,
}: {
  searchParams: Promise<ParametrosBusca>;
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const contexto = lerContextoBusca(await searchParams);
  if (!identificadorValido(id)) notFound();

  // Consultar primeiro o professor mantém o 404 institucional antes das
  // consultas de disciplinas vinculadas.
  const professor = await professorPublico(id);
  const disciplinas = await listarDisciplinasDoProfessor(id, await clienteOriginal());

  return (
    <main className="container flex flex-1 flex-col gap-4 py-5 sm:gap-6 sm:py-12">
      <Caminho
        itens={[
          { nome: "Início", href: "/" },
          {
            nome: contexto ? "Resultados da busca" : "Professores",
            href: contexto ? urlBusca(contexto) : "/professores",
            retornoBusca: !!contexto,
          },
          { nome: professor.nome },
        ]}
      />
      <Link
        href={contexto ? urlBusca(contexto) : "/professores"}
        className="back-link"
      >
        {contexto ? "← Voltar aos resultados da busca" : "← Buscar outro professor"}
      </Link>

      <div className="flex min-w-0 items-center gap-3 break-words sm:gap-5">
        <span className="avatar-initials large rounded-2xl! h-16! w-16! shrink-0 text-2xl! sm:h-28! sm:w-24! sm:text-4xl!" aria-hidden="true">{iniciaisProfessor(professor.nome)}</span>
        <div className="min-w-0">
        <span className="kicker">Professor</span>
        <h1 className="page-title mt-1">{professor.nome}</h1>
        <p className="lead mt-2">
          Unidade acadêmica: {nomeUnidade(professor)}
        </p>
        <div className="mt-2">
          <ReportarDadoIncorreto descricao={`Professor ${professor.nome} (ID ${professor.id})`} caminho={`/professores/${professor.id}`} />
        </div>
        </div>
      </div>

      <div>
        <h2 className="section-title">Disciplinas lecionadas</h2>
        <p className="mt-2 text-sm text-(--ink-soft)">
          Escolha a matéria abaixo. Você pode avaliar diretamente ou comparar os professores antes.
        </p>
        <DisciplinasProfessor
          professorId={id}
          disciplinas={disciplinas}
          contexto={contexto}
        />
      </div>
    </main>
  );
}
