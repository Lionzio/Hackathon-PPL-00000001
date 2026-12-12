import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import type { components } from "../api/tipos.gerado";
import { Entrevista } from "./Entrevista";

type Plano = components["schemas"]["PlanoMatriz"];
type Meta = components["schemas"]["MetaMatriz"];

const MISSAO = "Por que a organização existe?";
const VISAO = "Como vocês querem que a organização esteja daqui a alguns anos?";
const OBJETIVO = "Qual é o resultado mais importante a buscar agora?";
const META = "O que precisa acontecer para esse resultado ser alcançado?";
const MEDIDA = "Como vocês vão saber que deu certo?";
const PRAZO = "Até quando isso deve acontecer?";
const RESPONSAVEL = "Quem cuida disso?";

const PLANO_VAZIO: Plano = { missao: null, visao: null, objetivos: [], proxima_pergunta: "missao" };
const PLANO_NA_VISAO: Plano = { ...PLANO_VAZIO, missao: "Apoiar famílias.", proxima_pergunta: "visao" };

function planoComMeta(proxima: string | null, campos: Partial<Meta> = {}): Plano {
  return {
    missao: "Apoiar famílias.",
    visao: "Ser referência em acolhimento.",
    objetivos: [{
      id: 1,
      titulo: "Fortalecer a renda solidária",
      metas: [{
        id: 1,
        descricao: "Realizar uma feira artesanal",
        medida: null,
        prazo: null,
        responsavel: null,
        resultado: null,
        situacao: "incompleta",
        lacunas: ["medida", "prazo", "responsavel"],
        ...campos,
      }],
      tarefas: [],
      avanco: { concluidas: 0, total: 0 },
    }],
    proxima_pergunta: proxima,
  };
}

function json(dados: unknown, status = 200) {
  return new Response(JSON.stringify(dados), { status });
}

function responder(rotulo: string, valor: string) {
  fireEvent.change(screen.getByLabelText(rotulo), { target: { value: valor } });
  fireEvent.click(screen.getByRole("button", { name: "Avançar" }));
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("inicia na missão, com uma única pergunta e foco no campo", async () => {
  const buscar = vi.fn().mockResolvedValueOnce(json(PLANO_VAZIO));
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  expect(screen.getByRole("status").textContent).toBe("Carregando…");
  const campo = await screen.findByRole("textbox", { name: MISSAO });
  await waitFor(() => expect(document.activeElement).toBe(campo));
  expect(screen.getAllByRole("textbox")).toHaveLength(1);
  expect(screen.getByRole("status").textContent).toBe("Pergunta 1 de 7");
  expect(screen.queryByRole("button", { name: "Voltar" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Ainda não sei" })).toBeNull();
  expect(buscar).toHaveBeenCalledWith("/api/plano", expect.objectContaining({ method: "GET" }));
});

test("salva a visão e avança para a pergunta indicada pela API", async () => {
  const visao = "Ser referência em acolhimento.";
  const buscar = vi.fn()
    .mockResolvedValueOnce(json(PLANO_NA_VISAO))
    .mockResolvedValueOnce(json({ ...PLANO_NA_VISAO, visao, proxima_pergunta: "objetivo" }));
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  await screen.findByLabelText(VISAO);
  responder(VISAO, visao);

  expect(await screen.findByLabelText(OBJETIVO)).toBe(document.activeElement);
  expect(screen.getByRole("status").textContent).toBe("Pergunta 3 de 7");
  expect(buscar).toHaveBeenLastCalledWith("/api/entrevista/visao", expect.objectContaining({
    method: "PUT", body: JSON.stringify({ resposta: visao }),
  }));
});

test("exibe a recusa de resposta em branco junto ao campo e mantém o valor digitado", async () => {
  const buscar = vi.fn()
    .mockResolvedValueOnce(json(PLANO_NA_VISAO))
    .mockResolvedValueOnce(json({ codigo: "texto_obrigatorio", mensagem: "Informe uma resposta.", campo: "resposta" }, 422));
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  await screen.findByLabelText(VISAO);
  responder(VISAO, "   ");

  const erro = await screen.findByRole("alert");
  const campo = screen.getByLabelText<HTMLInputElement>(VISAO);
  expect(erro.textContent).toBe("Informe uma resposta.");
  expect(campo.getAttribute("aria-invalid")).toBe("true");
  expect(campo.getAttribute("aria-describedby")?.split(" ")).toContain(erro.id);
  expect(campo.value).toBe("   ");
  expect(document.activeElement).toBe(campo);
});

test("retoma na medida indicada pela API ao reabrir a entrevista", async () => {
  const plano = planoComMeta("medida");
  const buscar = vi.fn()
    .mockResolvedValueOnce(json({ ...plano, objetivos: [{ ...plano.objetivos[0], metas: [] }], proxima_pergunta: "meta" }))
    .mockResolvedValueOnce(json(plano))
    .mockResolvedValueOnce(json(plano));
  vi.stubGlobal("fetch", buscar);
  const primeiraVisita = render(<Entrevista />);

  await screen.findByLabelText(META);
  responder(META, "Realizar uma feira artesanal");
  await screen.findByLabelText(MEDIDA);
  primeiraVisita.unmount();
  render(<Entrevista />);

  expect(await screen.findByLabelText(MEDIDA)).toBeTruthy();
  expect(screen.getByRole("status").textContent).toBe("Pergunta 5 de 7");
  expect(buscar).toHaveBeenLastCalledWith("/api/plano", expect.objectContaining({ method: "GET" }));
});

test("envia null ao pular o prazo e retoma no responsável, com o prazo pulado", async () => {
  const depoisDePular = planoComMeta("responsavel", { medida: "10 expositores", lacunas: ["prazo", "responsavel"] });
  const buscar = vi.fn()
    .mockResolvedValueOnce(json(planoComMeta("prazo", { medida: "10 expositores" })))
    .mockResolvedValueOnce(json(depoisDePular))
    .mockResolvedValueOnce(json(depoisDePular));
  vi.stubGlobal("fetch", buscar);
  const primeiraVisita = render(<Entrevista />);

  expect((await screen.findByLabelText<HTMLInputElement>(PRAZO)).type).toBe("date");
  fireEvent.click(screen.getByRole("button", { name: "Ainda não sei" }));
  expect(await screen.findByLabelText(RESPONSAVEL)).toBeTruthy();
  expect(buscar).toHaveBeenLastCalledWith("/api/entrevista/prazo", expect.objectContaining({
    method: "PUT", body: JSON.stringify({ resposta: null }),
  }));

  primeiraVisita.unmount();
  render(<Entrevista />);
  await screen.findByLabelText(RESPONSAVEL);
  fireEvent.click(screen.getByRole("button", { name: "Voltar" }));
  expect(screen.getByLabelText<HTMLInputElement>(MEDIDA).value).toBe("10 expositores");
  expect(screen.queryByRole("button", { name: "Ainda não sei" })).toBeNull();
});

test("volta para uma resposta salva e mantém o rascunho da pergunta atual durante a revisão", async () => {
  const buscar = vi.fn()
    .mockResolvedValueOnce(json(PLANO_NA_VISAO))
    .mockResolvedValueOnce(json({ ...PLANO_NA_VISAO, missao: "Apoiar famílias no Recife." }));
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  fireEvent.change(await screen.findByLabelText(VISAO), { target: { value: "Rascunho de visão" } });
  fireEvent.click(screen.getByRole("button", { name: "Voltar" }));
  expect(screen.getByLabelText<HTMLInputElement>(MISSAO).value).toBe("Apoiar famílias.");
  expect(buscar).toHaveBeenCalledTimes(1);
  responder(MISSAO, "Apoiar famílias no Recife.");

  expect((await screen.findByLabelText<HTMLInputElement>(VISAO)).value).toBe("Rascunho de visão");
});

test("confirma a conclusão ao receber próxima pergunta nula", async () => {
  const buscar = vi.fn()
    .mockResolvedValueOnce(json(planoComMeta("responsavel", { medida: "10 expositores", prazo: "2027-01-02" })))
    .mockResolvedValueOnce(json(planoComMeta(null, { medida: "10 expositores", prazo: "2027-01-02", responsavel: "Coordenação de eventos" })));
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  await screen.findByLabelText(RESPONSAVEL);
  responder(RESPONSAVEL, "Coordenação de eventos");

  expect(await screen.findByRole("heading", { name: "Entrevista concluída" })).toBe(document.activeElement);
  expect(screen.queryByRole("button", { name: "Avançar" })).toBeNull();
});

test("permite repetir o carregamento após uma falha de rede", async () => {
  const buscar = vi.fn().mockRejectedValueOnce(new TypeError("falha de rede")).mockResolvedValueOnce(json(PLANO_VAZIO));
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  fireEvent.click(await screen.findByRole("button", { name: "Tentar de novo" }));

  expect(await screen.findByLabelText(MISSAO)).toBeTruthy();
});

test("desativa as ações durante o envio da data e mantém a data se a gravação falhar", async () => {
  let devolverResposta!: (resposta: Response) => void;
  const resposta = new Promise<Response>((resolver) => { devolverResposta = resolver; });
  const buscar = vi.fn()
    .mockResolvedValueOnce(json(planoComMeta("prazo", { medida: "10 expositores" })))
    .mockReturnValueOnce(resposta);
  vi.stubGlobal("fetch", buscar);
  render(<Entrevista />);

  await screen.findByLabelText(PRAZO);
  responder(PRAZO, "2027-01-02");

  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Salvando…" }).disabled).toBe(true);
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Voltar" }).disabled).toBe(true);
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Ainda não sei" }).disabled).toBe(true);
  expect(buscar).toHaveBeenLastCalledWith("/api/entrevista/prazo", expect.objectContaining({
    method: "PUT", body: JSON.stringify({ resposta: "2027-01-02" }),
  }));

  await act(async () => {
    devolverResposta(json({ codigo: "falha_interna", mensagem: "Não foi possível salvar." }, 500));
  });
  expect(screen.getByRole("alert").textContent).toBe("Não foi possível salvar.");
  expect(screen.getByLabelText<HTMLInputElement>(PRAZO).value).toBe("2027-01-02");
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Avançar" }).disabled).toBe(false);
});
