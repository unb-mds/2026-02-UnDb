/*
 * Tema da interface: escuro (padrão do projeto) ou claro, escolhido pelo
 * usuário e guardado só no navegador. A classe no <html> alimenta os tokens
 * de globals.css e a variante `dark:` do Tailwind.
 */
export type Tema = "escuro" | "claro";

export const CHAVE_TEMA = "undb-tema";
export const EVENTO_TEMA_ALTERADO = "undb:tema-alterado";

const CLASSE: Record<Tema, string> = { escuro: "dark", claro: "light" };

export function temaAtual(): Tema {
  return document.documentElement.classList.contains("light") ? "claro" : "escuro";
}

export function aplicarTema(tema: Tema) {
  const raiz = document.documentElement;
  raiz.classList.remove("dark", "light");
  raiz.classList.add(CLASSE[tema]);
  try {
    localStorage.setItem(CHAVE_TEMA, tema);
  } catch {
    // Sem armazenamento, a troca vale só para a página atual.
  }
  window.dispatchEvent(new Event(EVENTO_TEMA_ALTERADO));
}

/** Roda antes da primeira pintura para não piscar o tema escuro. */
export const scriptTemaInicial = `try{if(localStorage.getItem(${JSON.stringify(CHAVE_TEMA)})==="claro"){var r=document.documentElement;r.classList.remove("dark");r.classList.add("light")}}catch(e){}`;
