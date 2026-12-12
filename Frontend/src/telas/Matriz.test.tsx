import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { Matriz } from "./Matriz";

const META = {
  id: 7,
  descricao: "Realizar uma feira artesanal",
  medida: "Número de expositores",
  prazo: null as string | null,
  responsavel: null as string | null,
  resultado: null as string | null,
  situacao: "incompleta",
  lacunas: ["prazo", "responsavel"],
};

const PLANO = {
  missao: "Apoiar famílias do bairro",
  visao: null as string | null,
  objetivos: [
    { id: 3, titulo: "Aumentar a renda", metas: [META], tarefas: [], avanco: { concluidas: 0, total: 0 } },
  ],
  proxima_pergunta: null,
};

const VAZIO = { missao: null, visao: null, objetivos: [], proxima_pergunta: "missao" };

type Resposta = [status: number, corpo: unknown] | "sem rede";

/** `fetch` falso: responde por método e caminho, uma resposta por chamada; a última se repete. */
function simular(respostas: Record<string, Resposta[]>, permissoes = ["plano:ler", "plano:editar"]) {
  const filas: Record<string, Resposta[]> = {
    "GET /api/plano": [[200, PLANO]],
    "GET /api/sessao": [[200, { usuario: "gestao.teste", papel: "gestao", permissoes }]],
    ...respostas,
  };
  const buscar = vi.fn(async (url: string, opcoes: RequestInit) => {
    const fila = filas[`${opcoes.method} ${url}`];
    const resposta = fila.length > 1 ? fila.shift()! : fila[0];
    if (resposta === "sem rede") throw new TypeError("falha de rede");
    return new Response(JSON.stringify(resposta[1]), { status: resposta[0] });
  });
  vi.stubGlobal("fetch", buscar);
  return buscar;
}

function corpoEnviado(buscar: ReturnType<typeof simular>, metodo: string) {
  const chamada = buscar.mock.calls.find(([, opcoes]) => opcoes.method === metodo);
  return JSON.parse(chamada![1].body as string);
}

function digitar(rotulo: string | RegExp, valor: string) {
  fireEvent.change(screen.getByLabelText(rotulo), { target: { value: valor } });
}

const valorDe = (rotulo: string | RegExp) => (screen.getByLabelText(rotulo) as HTMLInputElement).value;
const abrir = async (nome: RegExp) => fireEvent.click(await screen.findByRole("button", { name: nome }));
const salvar = () => fireEvent.click(screen.getByRole("button", { name: "Salvar" }));

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("mostra o plano e as lacunas em palavras", async () => {
  simular({});
  render(<Matriz />);

  expect(await screen.findByText("Apoiar famílias do bairro")).toBeTruthy();
  expect(screen.getByText("Falta a visão")).toBeTruthy();
  expect(screen.getByRole("heading", { name: "Aumentar a renda" })).toBeTruthy();
  expect(screen.getByText("Incompleta")).toBeTruthy();
  expect(screen.getByText("Falta o prazo")).toBeTruthy();
  expect(screen.getByText("Falta o responsável")).toBeTruthy();
  expect(screen.queryByText("Falta a medida")).toBeNull();
});

test("completar a meta atualiza a situação e as lacunas com a resposta da API", async () => {
  const salva = {
    ...META,
    prazo: "2027-03-01",
    responsavel: "Coordenação de eventos",
    resultado: "12 expositores",
    situacao: "completa",
    lacunas: [],
  };
  const buscar = simular({ "PUT /api/metas/7": [[200, salva]] });
  render(<Matriz />);

  await abrir(/^Completar meta/);
  digitar("Prazo", "2027-03-01");
  digitar("Responsável", "Coordenação de eventos");
  digitar(/^Resultado alcançado/, "12 expositores");
  salvar();

  expect(await screen.findByText("Completa")).toBeTruthy();
  expect(screen.getByText("01/03/2027")).toBeTruthy();
  expect(screen.getByText("12 expositores")).toBeTruthy();
  expect(screen.queryByText(/^Falta o/)).toBeNull();
  expect(corpoEnviado(buscar, "PUT")).toEqual({
    descricao: "Realizar uma feira artesanal",
    medida: "Número de expositores",
    prazo: "2027-03-01",
    responsavel: "Coordenação de eventos",
    resultado: "12 expositores",
  });
});

test("erro da API aparece no campo indicado e mantém o que foi digitado", async () => {
  const mensagem = "O prazo deve ser hoje ou uma data futura.";
  simular({ "PUT /api/metas/7": [[422, { codigo: "data_passada", mensagem, campo: "prazo" }]] });
  render(<Matriz />);

  await abrir(/^Completar meta/);
  digitar("Prazo", "2020-01-01");
  digitar("Medida", "Quantidade de barracas");
  salvar();

  expect((await screen.findByRole("alert")).textContent).toBe(mensagem);
  const prazo = screen.getByLabelText("Prazo");
  expect(prazo.getAttribute("aria-invalid")).toBe("true");
  expect(screen.getByLabelText("Medida").getAttribute("aria-invalid")).toBe("false");
  expect(valorDe("Prazo")).toBe("2020-01-01");
  expect(valorDe("Medida")).toBe("Quantidade de barracas");
});

test("sem rede ao salvar, mantém o texto e permite tentar de novo", async () => {
  simular({ "PUT /api/metas/7": ["sem rede", [200, { ...META, medida: "Quantidade de barracas" }]] });
  render(<Matriz />);

  await abrir(/^Completar meta/);
  digitar("Medida", "Quantidade de barracas");
  salvar();
  expect(screen.getByRole("button", { name: "Salvando…" })).toHaveProperty("disabled", true);

  const tentar = await screen.findByRole("button", { name: "Tentar de novo" });
  expect(valorDe("Medida")).toBe("Quantidade de barracas");
  fireEvent.click(tentar);

  expect(await screen.findByText("Quantidade de barracas")).toBeTruthy();
});

test("inclui uma meta no objetivo", async () => {
  const nova = { ...META, id: 8, descricao: "Formar dez artesãs", medida: null, lacunas: ["medida", "prazo", "responsavel"] };
  const buscar = simular({ "POST /api/objetivos/3/metas": [[201, nova]] });
  render(<Matriz />);

  await abrir(/^Incluir meta/);
  digitar("Descrição da meta", "Formar dez artesãs");
  salvar();

  const titulo = await screen.findByRole("heading", { name: "Formar dez artesãs" });
  expect(within(titulo.closest("li")!).getByText("Falta a medida")).toBeTruthy();
  expect(screen.getByRole("heading", { name: "Realizar uma feira artesanal" })).toBeTruthy();
  expect(corpoEnviado(buscar, "POST")).toEqual({
    descricao: "Formar dez artesãs",
    medida: null,
    prazo: null,
    responsavel: null,
    resultado: null,
  });
});

test("objetivo recusado antes do fim da entrevista mantém o texto; aceito, entra na matriz", async () => {
  const mensagem = "Termine a entrevista antes.";
  const novo = { id: 4, titulo: "Ampliar parcerias", metas: [], tarefas: [], avanco: { concluidas: 0, total: 0 } };
  simular({
    "POST /api/objetivos": [
      [409, { codigo: "pergunta_fora_de_ordem", mensagem, campo: null }],
      [201, novo],
    ],
  });
  render(<Matriz />);

  await abrir(/^Incluir objetivo/);
  digitar("Título do objetivo", "Ampliar parcerias");
  salvar();
  expect((await screen.findByRole("alert")).textContent).toBe(mensagem);
  expect(valorDe("Título do objetivo")).toBe("Ampliar parcerias");

  salvar();
  expect(await screen.findByRole("heading", { name: "Ampliar parcerias" })).toBeTruthy();
});

test("informa a visão que faltava", async () => {
  const buscar = simular({ "PUT /api/entrevista/visao": [[200, { ...PLANO, visao: "Ser referência no bairro" }]] });
  render(<Matriz />);

  await abrir(/^Informar visão/);
  digitar("Visão", "Ser referência no bairro");
  salvar();

  expect(await screen.findByText("Ser referência no bairro")).toBeTruthy();
  expect(screen.queryByText("Falta a visão")).toBeNull();
  expect(corpoEnviado(buscar, "PUT")).toEqual({ resposta: "Ser referência no bairro" });
});

test("Consulta vê tudo, sem botões nem formulários", async () => {
  const buscar = simular({}, ["plano:ler"]);
  render(<Matriz />);

  expect(await screen.findByText("Realizar uma feira artesanal")).toBeTruthy();
  await Promise.all(buscar.mock.results.map(({ value }) => value));
  await new Promise((resolver) => setTimeout(resolver, 0));

  expect(buscar.mock.calls.map(([url]) => url)).toContain("/api/sessao");
  expect(screen.queryAllByRole("button")).toHaveLength(0);
  expect(screen.queryAllByRole("textbox")).toHaveLength(0);
});

test("plano vazio convida para a entrevista", async () => {
  simular({ "GET /api/plano": [[200, VAZIO]] });
  render(<Matriz />);

  expect(await screen.findByText(/Comece pela Entrevista/)).toBeTruthy();
  expect(screen.queryAllByRole("button")).toHaveLength(0);
});

test("sem rede ao abrir, avisa e permite tentar de novo", async () => {
  simular({ "GET /api/plano": ["sem rede", [200, PLANO]] });
  render(<Matriz />);
  expect(screen.getByText("Carregando…")).toBeTruthy();

  await abrir(/^Tentar de novo/);

  expect(await screen.findByText("Realizar uma feira artesanal")).toBeTruthy();
});
