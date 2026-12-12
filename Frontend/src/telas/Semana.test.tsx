import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { Semana } from "./Semana";

const GESTAO = ["plano:ler", "plano:editar", "tarefas:editar"];
const MODELOS = [
  { id: "feira", nome: "Feira artesanal", etapas: [{ titulo: "Divulgar a feira", semanas_antes: 2 }] },
  { id: "palestra", nome: "Palestra", etapas: [{ titulo: "Confirmar a escola", semanas_antes: 1 }] },
];

type Tarefa = {
  id: number;
  objetivo_id: number;
  titulo: string;
  prazo: string | null;
  situacao: string;
};

function tarefa(id: number, titulo: string, prazo: string | null): Tarefa {
  return { id, objetivo_id: 1, titulo, prazo, situacao: "a_fazer" };
}

/** O exemplo de referência, com uma tarefa atrasada no lugar de "Divulgar". */
function exemplo() {
  return [
    tarefa(1, "Confirmar local", null),
    tarefa(2, "Convidar expositores", "2026-12-12"),
    tarefa(3, "Reservar mesas", "2026-12-01"),
    tarefa(4, "Conferir materiais", "2026-12-26"),
    tarefa(5, "Realizar a feira", "2027-01-02"),
    tarefa(6, "Registrar resultados", "2027-01-09"),
  ];
}

function responder(status: number, corpo: unknown) {
  return new Response(JSON.stringify(corpo), { status });
}

/** API de mentira, com a semana de 07/12/2026 como atual e hoje em 12/12/2026. */
function simular({
  tarefas = exemplo(),
  permissoes = GESTAO,
  comObjetivo = true,
}: { tarefas?: Tarefa[]; permissoes?: string[]; comObjetivo?: boolean } = {}) {
  const api = { tarefas, foraDoAr: false, pedidos: [] as string[] };

  const buscar = vi.fn(async (url: string, opcoes: RequestInit = {}) => {
    const metodo = opcoes.method ?? "GET";
    const corpo = opcoes.body ? JSON.parse(String(opcoes.body)) : undefined;
    api.pedidos.push(`${metodo} ${url}${corpo ? ` ${JSON.stringify(corpo)}` : ""}`);
    if (api.foraDoAr) throw new TypeError("falha de rede");

    if (url === "/api/sessao") return responder(200, { usuario: "ficticio", papel: "gestao", permissoes });
    if (url === "/api/modelos") return responder(200, MODELOS);
    if (url === "/api/plano") {
      const concluidas = api.tarefas.filter(({ situacao }) => situacao === "concluida").length;
      const objetivo = {
        id: 1,
        titulo: "Aumentar a renda",
        metas: [],
        tarefas: api.tarefas,
        avanco: { concluidas, total: api.tarefas.length },
      };
      return responder(200, {
        missao: null,
        visao: null,
        objetivos: comObjetivo ? [objetivo] : [],
        proxima_pergunta: null,
      });
    }
    if (url.startsWith("/api/semana")) {
      const inicio = url.split("inicio=")[1] ?? "2026-12-07";
      const fim = new Date(Date.parse(inicio) + 6 * 86_400_000).toISOString().slice(0, 10);
      const aFazer = api.tarefas.filter(({ situacao }) => situacao === "a_fazer");
      const atrasadas = aFazer.filter(({ prazo }) => prazo && prazo < "2026-12-12");
      return responder(200, {
        inicio,
        fim,
        reprogramar: aFazer.filter(({ prazo }) => !prazo),
        atrasadas,
        da_semana: api.tarefas.filter(
          (item) => item.prazo && item.prazo >= inicio && item.prazo <= fim && !atrasadas.includes(item),
        ),
      });
    }
    if (url === "/api/objetivos/1/plano-de-acao") {
      api.tarefas = exemplo();
      return responder(201, {});
    }
    if (corpo.prazo < "2026-12-12") {
      return responder(422, { codigo: "data_passada", mensagem: "A nova data já passou.", campo: "prazo" });
    }
    const id = Number(url.split("/api/tarefas/")[1]);
    api.tarefas = api.tarefas.map((item) => (item.id === id ? { ...item, ...corpo } : item));
    return responder(200, api.tarefas.find((item) => item.id === id));
  });
  vi.stubGlobal("fetch", buscar);
  return api;
}

const grupo = (nome: string) => within(screen.getByRole("region", { name: nome }));

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("mostra os três grupos na ordem, com o período e cada tarefa em um só grupo (CA4.1)", async () => {
  simular();
  render(<Semana />);

  expect(await screen.findByText("De 07/12/2026 a 13/12/2026")).toBeTruthy();
  const nomes = screen.getAllByRole("heading", { level: 3 }).map(({ textContent }) => textContent);
  expect(nomes.slice(0, 3)).toEqual(["Para reprogramar", "Atrasadas", "Nesta semana"]);
  expect(grupo("Para reprogramar").getByText("Confirmar local")).toBeTruthy();
  expect(grupo("Atrasadas").getByText("Reservar mesas")).toBeTruthy();
  expect(grupo("Nesta semana").getByText("Convidar expositores")).toBeTruthy();
  expect(screen.getAllByText("Confirmar local")).toHaveLength(1);
  expect(screen.getAllByText("Convidar expositores")).toHaveLength(1);
  expect(grupo("Nesta semana").getByText(/Prazo: 12\/12\/2026/)).toBeTruthy();
});

test("concluir atualiza o avanço para 1 de 6, e reabrir volta a 0 de 6 (CA4.2)", async () => {
  const api = simular();
  render(<Semana />);

  expect(await screen.findByText("0 de 6 tarefas concluídas")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Concluir: Convidar expositores" }));

  expect(await screen.findByText("1 de 6 tarefas concluídas")).toBeTruthy();
  expect(grupo("Nesta semana").getByText("Concluída")).toBeTruthy();
  expect(api.pedidos).toContain('PATCH /api/tarefas/2 {"situacao":"concluida"}');

  const reabrir = await screen.findByRole("button", { name: "Reabrir: Convidar expositores" });
  await waitFor(() => expect((reabrir as HTMLButtonElement).disabled).toBe(false));
  fireEvent.click(await screen.findByRole("button", { name: "Reabrir: Convidar expositores" }));
  expect(await screen.findByText("0 de 6 tarefas concluídas")).toBeTruthy();
});

test("sem resposta ao concluir, a tarefa volta e permite tentar de novo (CA4.3)", async () => {
  const api = simular();
  render(<Semana />);
  const concluir = await screen.findByRole("button", { name: "Concluir: Convidar expositores" });

  api.foraDoAr = true;
  fireEvent.click(concluir);
  // Enquanto envia, mostra a nova situação com o botão desativado.
  expect(grupo("Nesta semana").getByText("Concluída")).toBeTruthy();
  expect((concluir as HTMLButtonElement).disabled).toBe(true);

  const deNovo = await screen.findByRole("button", { name: "Tentar de novo" });
  expect(grupo("Nesta semana").getByText("A fazer")).toBeTruthy();
  expect(screen.getByText("0 de 6 tarefas concluídas")).toBeTruthy();

  api.foraDoAr = false;
  fireEvent.click(deNovo);
  expect(await screen.findByText("1 de 6 tarefas concluídas")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Tentar de novo" })).toBeNull();
});

test("com nova data, a tarefa sai de reprogramar e aparece na semana dessa data (CA4.4)", async () => {
  const api = simular();
  render(<Semana />);

  fireEvent.click(await screen.findByRole("button", { name: "Nova data: Confirmar local" }));
  fireEvent.click(screen.getByRole("button", { name: "Salvar data" }));
  expect(screen.getByText("Informe a nova data.")).toBeTruthy();
  fireEvent.change(screen.getByLabelText("Nova data da tarefa"), { target: { value: "2026-12-15" } });
  fireEvent.click(screen.getByRole("button", { name: "Salvar data" }));

  await waitFor(() => expect(screen.queryByRole("region", { name: "Para reprogramar" })).toBeNull());
  expect(api.pedidos).toContain('PATCH /api/tarefas/1 {"prazo":"2026-12-15"}');

  const proxima = screen.getByRole("button", { name: "Próxima semana" }) as HTMLButtonElement;
  await waitFor(() => expect(proxima.disabled).toBe(false));
  fireEvent.click(proxima);
  expect(await screen.findByText("De 14/12/2026 a 20/12/2026")).toBeTruthy();
  expect(grupo("Nesta semana").getByText("Confirmar local")).toBeTruthy();
});

test("data recusada pela API aparece no campo, sem mudar a tarefa", async () => {
  simular();
  render(<Semana />);

  fireEvent.click(await screen.findByRole("button", { name: "Nova data: Confirmar local" }));
  const campo = screen.getByLabelText("Nova data da tarefa");
  fireEvent.change(campo, { target: { value: "2026-12-11" } });
  fireEvent.click(screen.getByRole("button", { name: "Salvar data" }));

  expect(await screen.findByText("A nova data já passou.")).toBeTruthy();
  expect(campo.getAttribute("aria-invalid")).toBe("true");
  expect(grupo("Para reprogramar").getByText("Confirmar local")).toBeTruthy();
});

test("semana sem tarefas avisa, e o botão volta à semana atual", async () => {
  simular();
  render(<Semana />);

  fireEvent.click(await screen.findByRole("button", { name: "Próxima semana" }));
  expect(await screen.findByText("Não há tarefas com prazo nesta semana.")).toBeTruthy();

  const atual = screen.getByRole("button", { name: "Semana atual" }) as HTMLButtonElement;
  await waitFor(() => expect(atual.disabled).toBe(false));
  fireEvent.click(atual);
  expect(await screen.findByText("De 07/12/2026 a 13/12/2026")).toBeTruthy();
});

test("o plano completo vem por semana, com as sem data no início (CA3.4)", async () => {
  simular({ tarefas: exemplo().reverse() });
  render(<Semana />);

  fireEvent.click(await screen.findByRole("button", { name: "Ver plano completo: Aumentar a renda" }));

  const semanas = screen.getAllByRole("heading", { level: 4 }).map(({ textContent }) => textContent);
  expect(semanas).toEqual([
    "Sem data",
    "De 30/11/2026 a 06/12/2026",
    "De 07/12/2026 a 13/12/2026",
    "De 21/12/2026 a 27/12/2026",
    "De 28/12/2026 a 03/01/2027",
    "De 04/01/2027 a 10/01/2027",
  ]);
});

test("Consulta vê as tarefas, sem botões de alterar", async () => {
  simular({ permissoes: ["plano:ler", "assistente:usar"] });
  render(<Semana />);

  expect(await screen.findByText("Convidar expositores")).toBeTruthy();
  expect(screen.queryByRole("button", { name: /Concluir|Reabrir|Nova data/ })).toBeNull();
});

test("Consulta não vê o formulário de gerar plano", async () => {
  simular({ tarefas: [], permissoes: ["plano:ler"] });
  render(<Semana />);

  expect(await screen.findByText("Sem plano de ação.")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Gerar plano" })).toBeNull();
});

test("sem objetivo, orienta a responder à entrevista", async () => {
  simular({ comObjetivo: false });
  render(<Semana />);

  expect(await screen.findByText(/tela Entrevista/)).toBeTruthy();
});

test("objetivo sem tarefas: mostra as etapas do modelo e gera o plano", async () => {
  const api = simular({ tarefas: [] });
  render(<Semana />);

  expect(await screen.findByText("Divulgar a feira")).toBeTruthy();
  fireEvent.change(screen.getByLabelText("Modelo do plano"), { target: { value: "palestra" } });
  expect(screen.getByText("Confirmar a escola")).toBeTruthy();
  fireEvent.change(screen.getByLabelText("Data do evento"), { target: { value: "2027-01-02" } });
  fireEvent.click(screen.getByRole("button", { name: "Gerar plano" }));

  expect(await screen.findByText("0 de 6 tarefas concluídas")).toBeTruthy();
  expect(api.pedidos).toContain(
    'POST /api/objetivos/1/plano-de-acao {"modelo_id":"palestra","data_evento":"2027-01-02"}',
  );
});

test("com a API fora do ar ao abrir, avisa e permite tentar de novo", async () => {
  const api = simular();
  api.foraDoAr = true;
  render(<Semana />);

  const deNovo = await screen.findByRole("button", { name: "Tentar de novo" });
  api.foraDoAr = false;
  fireEvent.click(deNovo);

  expect(await screen.findByText("Convidar expositores")).toBeTruthy();
});
