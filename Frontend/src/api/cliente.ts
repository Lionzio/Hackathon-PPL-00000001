import type { components } from "./tipos.gerado";

type Erro = components["schemas"]["Erro"];

/** Erro já traduzido para a pessoa, no formato único da API. */
export class ErroDaApi extends Error {
  readonly codigo: string;
  readonly campo: string | null;
  readonly status?: number;

  constructor({ codigo, mensagem, campo }: Erro, status?: number) {
    super(mensagem);
    this.name = "ErroDaApi";
    this.codigo = codigo;
    this.campo = campo ?? null;
    this.status = status;
  }
}

const SEM_RESPOSTA: Erro = {
  codigo: "sem_resposta",
  mensagem: "Não foi possível falar com o sistema. Nada foi perdido.",
  campo: null,
};

async function lerErro(resposta: Response): Promise<Erro> {
  const corpo: Partial<Erro> | null = await resposta.json().catch(() => null);
  // Sem `codigo`, a resposta não veio da API: é o Vite avisando que ela está fora do ar.
  return corpo?.codigo && corpo.mensagem ? (corpo as Erro) : SEM_RESPOSTA;
}

const ouvintesDaSessao = new Set<() => void>();

export function aoPerderSessao(ouvinte: () => void) {
  ouvintesDaSessao.add(ouvinte);
  return () => { ouvintesDaSessao.delete(ouvinte); };
}

type Opcoes = {
  metodo?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  corpo?: unknown;
  sinal?: AbortSignal;
};

/** Única porta de saída da web. As telas não chamam `fetch` diretamente. */
export function pedir(caminho: string, opcoes: Opcoes & { semCorpo: true }): Promise<void>;
export function pedir<T>(caminho: string, opcoes?: Opcoes): Promise<T>;
export async function pedir<T>(
  caminho: string,
  opcoes: Opcoes & { semCorpo?: boolean } = {},
): Promise<T | void> {
  const { metodo = "GET", corpo, sinal, semCorpo } = opcoes;
  const ouvintesDaChamada = [...ouvintesDaSessao];
  let resposta: Response;
  try {
    resposta = await fetch(`/api${caminho}`, {
      method: metodo,
      headers: corpo === undefined ? undefined : { "Content-Type": "application/json" },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
      signal: sinal,
    });
  } catch (erro) {
    if (sinal?.aborted) throw erro;
    throw new ErroDaApi(SEM_RESPOSTA);
  }
  if (!resposta.ok) {
    if (resposta.status === 401 && caminho !== "/sessao" && !sinal?.aborted) {
      for (const ouvinte of ouvintesDaChamada) {
        if (ouvintesDaSessao.has(ouvinte)) ouvinte();
      }
    }
    throw new ErroDaApi(await lerErro(resposta), resposta.status);
  }
  // Sair e avaliar respondem 204, sem corpo.
  if (semCorpo || resposta.status === 204) return;
  return resposta.json().catch(() => {
    throw new ErroDaApi(SEM_RESPOSTA, resposta.status);
  }) as Promise<T>;
}
