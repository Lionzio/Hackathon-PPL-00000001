import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "./App";

const MODELOS = [
  { id: "feira", nome: "Feira artesanal", etapas: [{ titulo: "Divulgar a feira", semanas_antes: 2 }] },
];

function responder(status: number, corpo: unknown) {
  return new Response(JSON.stringify(corpo), { status });
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("indica a tela atual e troca de tela pela navegação", () => {
  render(<App />);

  fireEvent.click(screen.getByRole("button", { name: "Matriz" }));

  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Matriz");
  expect(screen.getByRole("button", { name: "Matriz" }).getAttribute("aria-current")).toBe("page");
  expect(screen.getByRole("button", { name: "Entrevista" }).getAttribute("aria-current")).toBeNull();
});

test("mostra os modelos recebidos da API", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => responder(200, MODELOS)));
  render(<App />);

  fireEvent.click(screen.getByRole("button", { name: "Semana" }));

  expect(await screen.findByText("Divulgar a feira")).toBeTruthy();
});

test("com a API fora do ar, avisa e permite tentar de novo", async () => {
  const buscar = vi
    .fn()
    .mockRejectedValueOnce(new TypeError("falha de rede"))
    .mockResolvedValueOnce(responder(200, MODELOS));
  vi.stubGlobal("fetch", buscar);
  render(<App />);

  fireEvent.click(screen.getByRole("button", { name: "Semana" }));
  fireEvent.click(await screen.findByRole("button", { name: "Tentar de novo" }));

  expect(await screen.findByText("Feira artesanal")).toBeTruthy();
});
