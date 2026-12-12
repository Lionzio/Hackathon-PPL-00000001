import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { Assistente } from "./Assistente";

const RESPOSTA = {
  id: 7,
  resposta: "Há 1 tarefa nesta semana:\n- <b>Divulgar a feira</b>",
  fontes: [{ tipo: "tarefa", id: 2, titulo: "Divulgar a feira" }],
  origem: "sistema",
};

function responder(status: number, corpo: unknown) {
  return new Response(status === 204 ? null : JSON.stringify(corpo), { status });
}

function campo() {
  return screen.getByLabelText("Sua pergunta") as HTMLInputElement;
}

function botao(nome: string) {
  return screen.getByRole("button", { name: nome }) as HTMLButtonElement;
}

function perguntar(texto: string) {
  fireEvent.change(campo(), { target: { value: texto } });
  fireEvent.click(botao("Perguntar"));
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("avisa do envio à IA e o exemplo preenche o campo", () => {
  render(<Assistente />);

  fireEvent.click(botao("O que falta nas metas?"));

  expect(campo().value).toBe("O que falta nas metas?");
  expect(document.activeElement).toBe(campo());
  expect(screen.getByText(/podem ser enviados a um serviço de IA/)).toBeTruthy();
  expect(screen.getByText(/só consulta o plano.*não guarda o histórico/)).toBeTruthy();
});

test("espera com o botão desativado e mostra resposta em texto puro, fontes, origem e aviso", async () => {
  let entregar = (_: Response) => {};
  const buscar = vi.fn(() => new Promise<Response>((resolver) => (entregar = resolver)));
  vi.stubGlobal("fetch", buscar);
  render(<Assistente />);

  perguntar("O que fazer?");

  expect(screen.getByRole("status").textContent).toContain("Respondendo");
  expect(botao("Perguntar").disabled).toBe(true);
  entregar(responder(200, RESPOSTA));

  const fonte = await screen.findByText("Tarefa: Divulgar a feira");
  const regiao = fonte.closest('[role="status"]');
  expect(regiao?.textContent).toContain(RESPOSTA.resposta);
  expect(regiao?.querySelector("b")).toBeNull();
  expect(regiao?.textContent).toContain("Origem: Sistema, sem IA");
  expect(regiao?.textContent).toContain("Confira a resposta antes de usar.");
  expect(botao("Perguntar").disabled).toBe(false);
  expect(screen.queryByText("Exemplos de perguntas")).toBeNull();
  expect(buscar).toHaveBeenCalledExactlyOnceWith(
    "/api/assistente",
    expect.objectContaining({ method: "POST", body: '{"pergunta":"O que fazer?"}' }),
  );
});

test.each([
  ["Útil", true, "Você marcou esta resposta como útil."],
  ["Não útil", false, "Você marcou esta resposta como não útil."],
])("envia a avaliação %s e confirma", async (nome, util, confirmacao) => {
  const buscar = vi
    .fn()
    .mockResolvedValueOnce(responder(200, RESPOSTA))
    .mockResolvedValueOnce(responder(204, null));
  vi.stubGlobal("fetch", buscar);
  render(<Assistente />);

  perguntar("O que fazer?");
  fireEvent.click(await screen.findByRole("button", { name: nome }));

  expect(await screen.findByText(confirmacao)).toBeTruthy();
  expect(botao(nome).getAttribute("aria-pressed")).toBe("true");
  expect(buscar).toHaveBeenLastCalledWith(
    "/api/assistente/7/avaliacao",
    expect.objectContaining({ method: "POST", body: JSON.stringify({ util }) }),
  );
});

test("se a avaliação falha, não confirma e permite tentar de novo", async () => {
  const buscar = vi
    .fn()
    .mockResolvedValueOnce(responder(200, RESPOSTA))
    .mockRejectedValueOnce(new TypeError("falha de rede"))
    .mockResolvedValueOnce(responder(204, null));
  vi.stubGlobal("fetch", buscar);
  render(<Assistente />);

  perguntar("O que fazer?");
  fireEvent.click(await screen.findByRole("button", { name: "Não útil" }));
  const tentar = await screen.findByRole("button", { name: "Tentar de novo" });
  expect(screen.queryByText(/Você marcou/)).toBeNull();
  fireEvent.click(tentar);

  expect(await screen.findByText("Você marcou esta resposta como não útil.")).toBeTruthy();
});

test("mostra o erro de validação junto ao campo e mantém o texto", async () => {
  const longa = "a".repeat(501);
  const erro = { codigo: "texto_longo", mensagem: "Use até 500 caracteres na pergunta.", campo: "pergunta" };
  vi.stubGlobal("fetch", vi.fn(async () => responder(422, erro)));
  render(<Assistente />);

  perguntar(longa);

  const aviso = await screen.findByText(erro.mensagem);
  expect(campo().getAttribute("aria-describedby")).toContain(aviso.id);
  expect(campo().getAttribute("aria-invalid")).toBe("true");
  expect(campo().value).toBe(longa);
  expect(screen.queryByRole("button", { name: "Tentar de novo" })).toBeNull();
});

test("com a API fora do ar, mantém a pergunta e tenta de novo", async () => {
  const buscar = vi
    .fn()
    .mockRejectedValueOnce(new TypeError("falha de rede"))
    .mockResolvedValueOnce(responder(200, { ...RESPOSTA, origem: "groq", fontes: [] }));
  vi.stubGlobal("fetch", buscar);
  render(<Assistente />);

  perguntar("O que fazer?");
  const tentar = await screen.findByRole("button", { name: "Tentar de novo" });
  expect(campo().value).toBe("O que fazer?");
  fireEvent.click(tentar);

  expect(await screen.findByText("Origem: Groq (IA)")).toBeTruthy();
  expect(screen.queryByText("Fontes")).toBeNull();
  expect(buscar.mock.calls[1]).toEqual(buscar.mock.calls[0]);
});

test.each([
  ["groq", "Origem: Groq (IA)"],
  ["gemini", "Origem: Gemini (IA)"],
  ["sistema", "Origem: Sistema, sem IA"],
])("identifica a origem %s, mesmo sem fontes", async (origem, texto) => {
  const resposta = { id: 8, resposta: "Não encontrei isso nos registros.", fontes: [], origem };
  vi.stubGlobal("fetch", vi.fn(async () => responder(200, resposta)));
  render(<Assistente />);

  perguntar("Qual é o telefone da sede?");

  expect(await screen.findByText(texto)).toBeTruthy();
  expect(screen.getByText("Não encontrei isso nos registros.")).toBeTruthy();
  expect(screen.queryByText("Fontes")).toBeNull();
});
