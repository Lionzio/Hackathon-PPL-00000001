import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "./App";
import { pedir } from "./api/cliente";
import type { Sessao } from "./api/useSessao";

const CONSULTA: Sessao = {
  usuario: "consulta.demo",
  papel: "consulta",
  permissoes: ["plano:ler", "assistente:usar"],
};
const GESTAO: Sessao = {
  usuario: "gestao.demo",
  papel: "gestao",
  permissoes: [...CONSULTA.permissoes, "plano:editar", "tarefas:editar", "registros:ler", "registros:criar"],
};
const ADMINISTRACAO: Sessao = {
  usuario: "administracao.demo",
  papel: "administracao",
  permissoes: [...GESTAO.permissoes, "usuarios:gerir", "auditoria:ler"],
};
const MODELOS = [
  { id: "feira", nome: "Feira artesanal", etapas: [{ titulo: "Divulgar a feira", semanas_antes: 2 }] },
];

function responder(status: number, corpo: unknown) {
  return new Response(JSON.stringify(corpo), { status });
}

function simularApi(buscar: typeof fetch) {
  vi.stubGlobal("fetch", async (caminho: RequestInfo | URL, opcoes?: RequestInit) => {
    if (caminho === "/api/plano") {
      return responder(200, { missao: null, visao: null, objetivos: [], proxima_pergunta: "missao" });
    }

    return buscar(caminho, opcoes);
  });
}

function semSessao() {
  return responder(401, { codigo: "nao_autenticado", mensagem: "Entre para continuar." });
}

async function preencherLogin(usuario: string, senha: string) {
  fireEvent.change(await screen.findByLabelText("Usuário"), { target: { value: usuario } });
  fireEvent.change(screen.getByLabelText("Senha"), { target: { value: senha } });
  fireEvent.click(screen.getByRole("button", { name: "Entrar" }));
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("sem sessão, mostra apenas o login e mantém a navegação oculta", async () => {
  const buscar = vi.fn(async () => semSessao());
  simularApi(buscar);
  render(<App />);

  expect(screen.getByRole("status").textContent).toBe("Verificando sua sessão…");
  expect(await screen.findByRole("button", { name: "Entrar" })).toBeTruthy();
  expect(screen.queryByRole("navigation")).toBeNull();
  expect(screen.queryByRole("button", { name: "Sair" })).toBeNull();
  expect(buscar).toHaveBeenCalledWith("/api/sessao", expect.objectContaining({ method: "GET" }));
});

test.each([
  { sessao: GESTAO, telas: ["Entrevista", "Matriz", "Semana", "Painel", "Assistente"] },
  { sessao: CONSULTA, telas: ["Matriz", "Semana", "Painel", "Assistente"] },
  { sessao: ADMINISTRACAO, telas: ["Entrevista", "Matriz", "Semana", "Painel", "Assistente", "Acesso"] },
])("ao entrar como $sessao.papel, oferece só o menu permitido", async ({ sessao, telas }) => {
  const buscar = vi.fn().mockResolvedValueOnce(semSessao()).mockResolvedValueOnce(responder(200, sessao));
  simularApi(buscar);
  render(<App />);

  await preencherLogin(sessao.usuario, " senha fictícia ");

  const menu = await screen.findByRole("navigation", { name: "Principal" });
  expect(within(menu).getAllByRole("button").map((botao) => botao.textContent)).toEqual(telas);
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(telas[0]);
  expect(screen.queryByLabelText("Senha")).toBeNull();
  expect(buscar).toHaveBeenLastCalledWith("/api/sessao", expect.objectContaining({
    method: "POST",
    body: JSON.stringify({ usuario: sessao.usuario, senha: " senha fictícia " }),
  }));
});

test("recupera uma sessão existente e indica a tela atual ao navegar", async () => {
  simularApi(vi.fn(async () => responder(200, GESTAO)));
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Matriz" }));

  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Matriz");
  expect(screen.getByRole("button", { name: "Matriz" }).getAttribute("aria-current")).toBe("page");
  expect(screen.getByRole("button", { name: "Entrevista" }).getAttribute("aria-current")).toBeNull();
});

test("mostra uma mensagem única para credenciais inválidas e limpa só a senha", async () => {
  const buscar = vi.fn()
    .mockResolvedValueOnce(semSessao())
    .mockResolvedValueOnce(responder(401, { codigo: "credenciais_invalidas", mensagem: "Erro de usuário." }))
    .mockResolvedValueOnce(responder(401, { codigo: "credenciais_invalidas", mensagem: "Erro de senha." }));
  simularApi(buscar);
  render(<App />);

  await preencherLogin("gestao.demo", " senha fictícia ");

  expect((await screen.findByRole("alert")).textContent).toBe("Usuário ou senha inválidos.");
  expect((screen.getByLabelText<HTMLInputElement>("Usuário")).value).toBe("gestao.demo");
  expect((screen.getByLabelText<HTMLInputElement>("Senha")).value).toBe("");
  expect(document.activeElement).toBe(screen.getByLabelText("Senha"));

  await preencherLogin("gestao.demo", "outra senha fictícia");
  expect((await screen.findByRole("alert")).textContent).toBe("Usuário ou senha inválidos.");
});

test("desativa o formulário enquanto o login está em andamento", async () => {
  let responderLogin!: (resposta: Response) => void;
  const resposta = new Promise<Response>((resolver) => { responderLogin = resolver; });
  const buscar = vi.fn().mockResolvedValueOnce(semSessao()).mockReturnValueOnce(resposta);
  simularApi(buscar);
  render(<App />);

  await preencherLogin("gestao.demo", "senha fictícia");

  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Entrando…" }).disabled).toBe(true);
  fireEvent.click(screen.getByRole("button", { name: "Entrando…" }));
  expect(buscar).toHaveBeenCalledTimes(2);

  await act(async () => { responderLogin(responder(200, GESTAO)); });
  expect(screen.getByRole("navigation")).toBeTruthy();
});

test("permite repetir a verificação de sessão após erro de rede", async () => {
  const buscar = vi.fn().mockRejectedValueOnce(new TypeError("falha de rede")).mockResolvedValueOnce(responder(200, CONSULTA));
  simularApi(buscar);
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Tentar de novo" }));

  expect((await screen.findByRole("heading", { level: 1 })).textContent).toBe("Matriz");
});

test("volta ao login quando a API confirma a saída sem corpo", async () => {
  const buscar = vi.fn().mockResolvedValueOnce(responder(200, GESTAO)).mockResolvedValueOnce(new Response(null, { status: 204 }));
  simularApi(buscar);
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Sair" }));

  expect(await screen.findByRole("button", { name: "Entrar" })).toBeTruthy();
  expect(screen.queryByRole("navigation")).toBeNull();
  expect(buscar).toHaveBeenLastCalledWith("/api/sessao", expect.objectContaining({ method: "DELETE" }));
});

test("avisa quando não consegue sair e permite repetir a operação", async () => {
  const buscar = vi.fn()
    .mockResolvedValueOnce(responder(200, GESTAO))
    .mockRejectedValueOnce(new TypeError("falha de rede"))
    .mockResolvedValueOnce(new Response(null, { status: 204 }));
  simularApi(buscar);
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Sair" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Não foi possível sair. Tente novamente.");
  expect(screen.getByRole("navigation")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Sair" }));

  expect(await screen.findByRole("button", { name: "Entrar" })).toBeTruthy();
});

test("401 de outra tela encerra a sessão da interface", async () => {
  const buscar = vi.fn().mockResolvedValueOnce(responder(200, GESTAO)).mockResolvedValueOnce(semSessao());
  simularApi(buscar);
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Semana" }));

  expect(await screen.findByRole("button", { name: "Entrar" })).toBeTruthy();
  expect(screen.getByRole("status").textContent).toBe("Sua sessão terminou. Entre novamente.");
  expect(screen.queryByRole("navigation")).toBeNull();
});

test("um 401 atrasado de uma sessão encerrada não derruba o novo login", async () => {
  let responderPainel!: (resposta: Response) => void;
  const respostaAntiga = new Promise<Response>((resolver) => { responderPainel = resolver; });
  const buscar = vi.fn()
    .mockResolvedValueOnce(responder(200, GESTAO))
    .mockReturnValueOnce(respostaAntiga)
    .mockResolvedValueOnce(new Response(null, { status: 204 }))
    .mockResolvedValueOnce(responder(200, CONSULTA));
  simularApi(buscar);
  render(<App />);

  const sair = await screen.findByRole("button", { name: "Sair" });
  const pedido = pedir("/painel");
  fireEvent.click(sair);
  await preencherLogin("consulta.demo", "senha fictícia");
  expect(await screen.findByRole("heading", { name: "Matriz", level: 1 })).toBeTruthy();

  await act(async () => {
    responderPainel(semSessao());
    await expect(pedido).rejects.toMatchObject({ status: 401 });
  });

  expect(screen.getByRole("navigation")).toBeTruthy();
});

test("mostra os modelos recebidos da API", async () => {
  const buscar = vi.fn().mockResolvedValueOnce(responder(200, GESTAO)).mockResolvedValueOnce(responder(200, MODELOS));
  simularApi(buscar);
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Semana" }));

  expect(await screen.findByText("Divulgar a feira")).toBeTruthy();
});

test("com a API fora do ar na Semana, avisa e permite tentar de novo", async () => {
  const buscar = vi.fn()
    .mockResolvedValueOnce(responder(200, GESTAO))
    .mockRejectedValueOnce(new TypeError("falha de rede"))
    .mockResolvedValueOnce(responder(200, MODELOS));
  simularApi(buscar);
  render(<App />);

  fireEvent.click(await screen.findByRole("button", { name: "Semana" }));
  fireEvent.click(await screen.findByRole("button", { name: "Tentar de novo" }));

  expect(await screen.findByText("Feira artesanal")).toBeTruthy();
});
