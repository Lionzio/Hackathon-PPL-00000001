import type { components } from "./tipos.gerado";

type Erro = components["schemas"]["Erro"];

/** Erro já traduzido para a pessoa, no formato único da API. */
export class ErroDaApi extends Error {
  readonly codigo: string;
  readonly campo: string | null;

  constructor({ codigo, mensagem, campo }: Erro) {
    super(mensagem);
    this.name = "ErroDaApi";
    this.codigo = codigo;
    this.campo = campo ?? null;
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

/** Única porta de saída da web. As telas não chamam `fetch` diretamente. */
export async function pedir<T>(
  caminho: string,
  opcoes: { metodo?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE"; corpo?: unknown; sinal?: AbortSignal } = {},
): Promise<T> {
  const { metodo = "GET", corpo, sinal } = opcoes;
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
  if (!resposta.ok) throw new ErroDaApi(await lerErro(resposta));
  // Sair e avaliar respondem 204, sem corpo.
  if (resposta.status === 204) return undefined as T;
  return resposta.json() as Promise<T>;
}
