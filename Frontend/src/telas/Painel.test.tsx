import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import type { components } from "../api/tipos.gerado";
import { Painel } from "./Painel";

type Dados = components["schemas"]["PainelMatriz"];

const ATA = { id: 1, tipo: "ata" as const, data: "2026-12-05", texto: "Reunião sobre a feira." };
const OFICINA = { id: 2, tipo: "atendimento" as const, data: "2026-12-10", atividade: "Oficina", total: 18 };
const RODA = { id: 3, tipo: "atendimento" as const, data: "2026-12-11", atividade: "Roda de conversa", total: 12 };
const VAZIO: Dados = { objetivos: [], registros: [], total_atendimentos: 0 };
const CHEIO: Dados = {
  objetivos: [
    {
      id: 1,
      titulo: "Fortalecer a renda solidária",
      metas: [
        {
          id: 1,
          descricao: "Realizar uma feira artesanal",
          medida: "10 expositores",
          prazo: "2027-01-02",
          responsavel: null,
          resultado: "12 expositores",
          situacao: "incompleta",
          lacunas: ["responsavel"],
        },
      ],
      tarefas: [],
      avanco: { concluidas: 1, total: 6 },
    },
    { id: 2, titulo: "Ampliar o acolhimento", metas: [], tarefas: [], avanco: { concluidas: 0, total: 0 } },
  ],
  registros: [RODA, OFICINA, ATA],
  total_atendimentos: 30,
};
const GESTAO = ["plano:ler", "registros:ler", "registros:criar"];

/** API falsa: cada gravação aceita troca o painel pelo próximo da fila. */
function simularApi(
  paineis: Dados[],
  { permissoes = GESTAO, gravar = () => new Response("{}", { status: 201 }) as Response | Promise<Response> } = {},
) {
  const enviados: unknown[] = [];
  let atual = 0;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, opcoes: RequestInit = {}) => {
      if (url === "/api/sessao") {
        return new Response(JSON.stringify({ usuario: "conta.demo", papel: "gestao", permissoes }));
      }
      if (url === "/api/registros" && opcoes.method === "POST") {
        enviados.push(JSON.parse(String(opcoes.body)));
        const resposta = await gravar();
        if (resposta.ok) atual = Math.min(atual + 1, paineis.length - 1);
        return resposta;
      }
      return new Response(JSON.stringify(paineis[atual]));
    }),
  );
  return enviados;
}

const escrever = (rotulo: string, value: string) =>
  fireEvent.change(screen.getByLabelText(rotulo), { target: { value } });
const clicar = (name: string) => fireEvent.click(screen.getByRole("button", { name }));
const registros = () =>
  within(screen.getByRole("list", { name: "Registros" }))
    .getAllByRole("listitem")
    .map((item) => item.textContent);

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("mostra o total 30, o avanço de cada objetivo e as metas (CA5.3, RN16, RN23)", async () => {
  simularApi([CHEIO]);
  render(<Painel />);

  expect(await screen.findByText("30")).toBeTruthy();
  expect(screen.getByText("1 de 6 tarefas concluídas")).toBeTruthy();
  expect(screen.getByText("sem plano de ação")).toBeTruthy();
  expect(screen.getByText("Incompleta. Falta: responsável")).toBeTruthy();
  expect(screen.getByText("02/01/2027")).toBeTruthy();
  const medida = screen.getByText("10 expositores").parentElement;
  expect(medida?.nextElementSibling?.textContent).toBe("Resultado alcançado12 expositores");
});

test("lista do mais recente ao mais antigo e filtra por tipo (CA5.1, RN20)", async () => {
  simularApi([CHEIO]);
  render(<Painel />);
  await screen.findByRole("list", { name: "Registros" });

  const ata = "Ata · 05/12/2026Reunião sobre a feira.";
  const oficina = "Atendimento · 10/12/2026Oficina: 18 atendimentos";
  const roda = "Atendimento · 11/12/2026Roda de conversa: 12 atendimentos";
  expect(registros()).toEqual([roda, oficina, ata]);

  clicar("Atas");
  expect(registros()).toEqual([ata]);
  expect(screen.getByRole("button", { name: "Atas" }).getAttribute("aria-pressed")).toBe("true");

  clicar("Atendimentos");
  expect(registros()).toEqual([roda, oficina]);
});

test("registrar atendimento envia o total como número e atualiza o painel", async () => {
  let liberar = (_: Response) => {};
  const antes = { ...CHEIO, registros: [OFICINA], total_atendimentos: 18 };
  const depois = { ...CHEIO, registros: [RODA, OFICINA], total_atendimentos: 30 };
  const enviados = simularApi([antes, depois], {
    gravar: () => new Promise<Response>((resolver) => (liberar = resolver)),
  });
  render(<Painel />);
  fireEvent.click(await screen.findByLabelText("Atendimento"));
  expect(screen.getByText("Não escreva nomes nem informações de saúde de crianças ou famílias.")).toBeTruthy();

  escrever("Data", "2026-12-11");
  escrever("Atividade", "Roda de conversa");
  escrever("Total de atendimentos", "12");
  clicar("Registrar atendimento");

  const enviando = (await screen.findByRole("button", { name: "Salvando…" })) as HTMLButtonElement;
  expect(enviando.disabled).toBe(true);
  expect(enviados).toEqual([{ tipo: "atendimento", data: "2026-12-11", atividade: "Roda de conversa", total: 12 }]);

  // O navegador faz isto sozinho ao desativar o botão; o jsdom, não.
  enviando.blur();
  liberar(new Response("{}", { status: 201 }));
  expect(await screen.findByText("30")).toBeTruthy();
  expect(screen.getByText("Atendimento registrado.")).toBeTruthy();
  expect(registros()).toHaveLength(2);
  expect(document.activeElement?.textContent).toBe("Registrar atendimento");
});

test("ata registrada aparece no painel e no filtro de atas (CA5.1)", async () => {
  const enviados = simularApi([VAZIO, { ...VAZIO, registros: [ATA] }]);
  render(<Painel />);
  await screen.findByLabelText("Texto da ata");
  clicar("Atas");

  escrever("Data", "2026-12-05");
  escrever("Texto da ata", "Reunião sobre a feira.");
  clicar("Registrar ata");

  await screen.findByRole("list", { name: "Registros" });
  expect(registros()).toEqual(["Ata · 05/12/2026Reunião sobre a feira."]);
  expect(enviados).toEqual([{ tipo: "ata", data: "2026-12-05", texto: "Reunião sobre a feira." }]);
});

test.each(["-1", "1,5", "12.0", "dez", "", "2147483648"])(
  "recusa o total %j junto ao campo, sem enviar (CA5.2)",
  async (valor) => {
    const enviados = simularApi([CHEIO]);
    render(<Painel />);
    fireEvent.click(await screen.findByLabelText("Atendimento"));
    escrever("Atividade", "Oficina");
    escrever("Total de atendimentos", valor);
    clicar("Registrar atendimento");

    const campo = screen.getByLabelText("Total de atendimentos") as HTMLInputElement;
    expect(campo.getAttribute("aria-invalid")).toBe("true");
    expect(screen.getByRole("alert").textContent).toContain("Informe um número inteiro");
    expect(campo.value).toBe(valor);
    expect(enviados).toEqual([]);
    expect(screen.getByText("30")).toBeTruthy();
  },
);

test("erro da API aparece no campo indicado e o texto digitado permanece", async () => {
  const erro = { codigo: "data_futura", mensagem: "A data não pode ser futura.", campo: "data" };
  simularApi([CHEIO], { gravar: () => new Response(JSON.stringify(erro), { status: 422 }) });
  render(<Painel />);
  await screen.findByLabelText("Texto da ata");
  escrever("Texto da ata", "Pauta da feira");
  clicar("Registrar ata");

  expect((await screen.findByRole("alert")).textContent).toBe(erro.mensagem);
  expect(screen.getByLabelText("Data").getAttribute("aria-invalid")).toBe("true");
  expect((screen.getByLabelText("Texto da ata") as HTMLTextAreaElement).value).toBe("Pauta da feira");
});

test("Consulta vê os totais e a explicação, sem formulário (CA10.1, CA10.2)", async () => {
  simularApi([{ ...CHEIO, registros: [] }], { permissoes: ["plano:ler", "assistente:usar"] });
  render(<Painel />);

  expect(await screen.findByText(/Seu papel vê só os totais/)).toBeTruthy();
  expect(screen.getByText("30")).toBeTruthy();
  expect(screen.queryByRole("heading", { name: "Registrar" })).toBeNull();
  expect(screen.queryByRole("button")).toBeNull();
});

test("painel vazio explica o que aparecerá ali", async () => {
  simularApi([VAZIO]);
  render(<Painel />);
  expect(screen.getByText("Carregando…")).toBeTruthy();

  expect(await screen.findByText(/Nenhum objetivo ainda/)).toBeTruthy();
  expect(await screen.findByText(/Nada registrado ainda/)).toBeTruthy();
});

test("com a API fora do ar, um só clique em Tentar de novo recupera a tela inteira", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("falha de rede")));
  render(<Painel />);
  const botao = await screen.findByRole("button", { name: "Tentar de novo" });
  await screen.findByText(/Não foi possível falar com o sistema/);

  simularApi([CHEIO]);
  fireEvent.click(botao);

  expect(await screen.findByText("30")).toBeTruthy();
  expect(await screen.findByRole("button", { name: "Registrar ata" })).toBeTruthy();
  expect(screen.queryByRole("alert")).toBeNull();
});
