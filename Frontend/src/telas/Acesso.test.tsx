import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { Acesso } from "./Acesso";

const ADMIN = { id: 1, usuario: "admin.demo", papel: "administracao", ativo: true };
const GESTAO = { id: 2, usuario: "gestao.demo", papel: "gestao", ativo: true };
const CONSULTA = { id: 3, usuario: "consulta.demo", papel: "consulta", ativo: false };
const CONTAS = [ADMIN, GESTAO, CONSULTA];

const SEM_PERMISSAO = {
  codigo: "sem_permissao",
  mensagem: "Sua conta não tem permissão para isso.",
  campo: null,
};
const ULTIMA = {
  codigo: "ultima_administracao",
  mensagem: "A última conta de Administração ativa não pode ser rebaixada nem desativada.",
  campo: null,
};

/** Responde às chamadas na ordem dada; a primeira é sempre a busca da lista. */
function simularApi(...respostas: [number, unknown][]) {
  const buscar = vi.fn<typeof fetch>();
  for (const [status, corpo] of respostas) {
    buscar.mockResolvedValueOnce(new Response(JSON.stringify(corpo), { status }));
  }
  vi.stubGlobal("fetch", buscar);
  return buscar;
}

function chamada(buscar: ReturnType<typeof simularApi>, indice: number) {
  const [caminho, opcoes] = buscar.mock.calls[indice];
  return [opcoes?.method, caminho, JSON.parse(String(opcoes?.body))];
}

async function itemDe(usuario: string) {
  const titulo = await screen.findByRole("heading", { level: 3, name: usuario });
  return within(titulo.closest("li")!);
}

const clicar = (nome: string) => fireEvent.click(screen.getByRole("button", { name: nome }));

async function preencherNovaConta(usuario: string, senha: string) {
  fireEvent.change(await screen.findByLabelText("Usuário"), { target: { value: usuario } });
  fireEvent.change(screen.getByLabelText("Senha"), { target: { value: senha } });
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("lista usuário, papel e situação em texto", async () => {
  simularApi([200, CONTAS]);
  render(<Acesso />);

  expect(screen.getByText("Carregando…")).toBeTruthy();
  const gestao = await itemDe("gestao.demo");
  expect(gestao.getByText("Papel: Gestão")).toBeTruthy();
  expect(gestao.getByText("Situação: Ativa")).toBeTruthy();
  expect((await itemDe("consulta.demo")).getByText("Situação: Desativada")).toBeTruthy();
});

test("cria a conta com o papel escolhido e limpa a senha", async () => {
  const nova = { id: 4, usuario: "gestao.eventos", papel: "gestao", ativo: true };
  const buscar = simularApi([200, CONTAS], [201, nova]);
  render(<Acesso />);

  await preencherNovaConta("gestao.eventos", "senha ficticia");
  fireEvent.click(screen.getByRole("radio", { name: "Gestão" }));
  clicar("Criar conta");

  expect((await itemDe("gestao.eventos")).getByText("Papel: Gestão")).toBeTruthy();
  expect(chamada(buscar, 1)).toEqual([
    "POST",
    "/api/usuarios",
    { usuario: "gestao.eventos", senha: "senha ficticia", papel: "gestao" },
  ]);
  expect(screen.getByRole("status").textContent).toContain("gestao.eventos criada");
  await waitFor(() => expect(screen.getByLabelText<HTMLInputElement>("Senha").value).toBe(""));
});

test("usuário repetido: erro junto ao campo, usuário mantido e senha limpa", async () => {
  const mensagem = "Já existe uma conta com esse usuário.";
  simularApi([200, CONTAS], [409, { codigo: "usuario_existente", mensagem, campo: "usuario" }]);
  render(<Acesso />);

  await preencherNovaConta("gestao.demo", "senha ficticia");
  clicar("Criar conta");

  const erro = await screen.findByText(mensagem);
  const campo = screen.getByLabelText<HTMLInputElement>("Usuário");
  expect(campo.getAttribute("aria-describedby")).toContain(erro.id);
  expect(campo.value).toBe("gestao.demo");
  expect(document.activeElement).toBe(campo);
  await waitFor(() => expect(screen.getByLabelText<HTMLInputElement>("Senha").value).toBe(""));
  expect(screen.getAllByRole("listitem")).toHaveLength(3);
});

test("senha curta não é enviada", async () => {
  const buscar = simularApi([200, CONTAS]);
  render(<Acesso />);

  await preencherNovaConta("gestao.eventos", "123456789");
  clicar("Criar conta");

  expect(screen.getByRole("alert").textContent).toBe("A senha precisa ter de 10 a 128 caracteres.");
  expect(buscar).toHaveBeenCalledTimes(1);
});

test("troca o papel só depois da resposta da API", async () => {
  let responder!: (resposta: Response) => void;
  const buscar = simularApi([200, CONTAS]);
  buscar.mockReturnValueOnce(new Promise((resolver) => (responder = resolver)));
  render(<Acesso />);
  const gestao = await itemDe("gestao.demo");

  clicar("Trocar papel de gestao.demo");
  expect(document.activeElement).toBe(gestao.getByRole("radio", { name: "Gestão" }));
  fireEvent.click(gestao.getByRole("radio", { name: "Consulta" }));
  clicar("Salvar papel");

  expect(gestao.getByText("Papel: Gestão")).toBeTruthy();
  expect(gestao.getByRole("button", { name: "Enviando…" }).hasAttribute("disabled")).toBe(true);

  responder(new Response(JSON.stringify({ ...GESTAO, papel: "consulta" })));

  expect(await gestao.findByText("Papel: Consulta")).toBeTruthy();
  expect(chamada(buscar, 1)).toEqual(["PATCH", "/api/usuarios/2", { papel: "consulta" }]);
  expect(screen.getByRole("status").textContent).toContain("agora tem o papel Consulta");
  await waitFor(() =>
    expect(document.activeElement?.getAttribute("aria-label")).toBe("Trocar papel de gestao.demo"),
  );
});

test("recusa ao rebaixar a última Administração mantém a conta como estava", async () => {
  simularApi([200, CONTAS], [409, ULTIMA]);
  render(<Acesso />);
  const admin = await itemDe("admin.demo");

  clicar("Trocar papel de admin.demo");
  fireEvent.click(admin.getByRole("radio", { name: "Consulta" }));
  clicar("Salvar papel");

  expect((await admin.findByRole("alert")).textContent).toBe(ULTIMA.mensagem);
  expect(admin.getByText("Papel: Administração")).toBeTruthy();
  expect(admin.getByRole<HTMLInputElement>("radio", { name: "Administração" }).checked).toBe(true);
});

test("desativa só depois de confirmar", async () => {
  const buscar = simularApi([200, CONTAS], [200, { ...GESTAO, ativo: false }]);
  render(<Acesso />);
  const gestao = await itemDe("gestao.demo");

  clicar("Desativar gestao.demo");
  expect(gestao.getByText(/sessões abertas dessa conta serão encerradas/)).toBeTruthy();
  expect(document.activeElement).toBe(gestao.getByRole("form"));
  expect(buscar).toHaveBeenCalledTimes(1);

  clicar("Desativar conta");

  expect(await gestao.findByText("Situação: Desativada")).toBeTruthy();
  expect(chamada(buscar, 1)).toEqual(["PATCH", "/api/usuarios/2", { ativo: false }]);
});

test("recusa ao desativar a última Administração mantém a conta ativa", async () => {
  simularApi([200, CONTAS], [409, ULTIMA]);
  render(<Acesso />);
  const admin = await itemDe("admin.demo");

  clicar("Desativar admin.demo");
  clicar("Desativar conta");

  expect((await admin.findByRole("alert")).textContent).toBe(ULTIMA.mensagem);
  expect(admin.getByText("Situação: Ativa")).toBeTruthy();
});

test("cancelar a desativação não chama a API e devolve o foco ao botão", async () => {
  const buscar = simularApi([200, CONTAS]);
  render(<Acesso />);
  await itemDe("gestao.demo");

  clicar("Desativar gestao.demo");
  clicar("Cancelar");

  expect(screen.queryByRole("button", { name: "Desativar conta" })).toBeNull();
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Desativar gestao.demo" }));
  expect(buscar).toHaveBeenCalledTimes(1);
});

test("reativa a conta", async () => {
  const buscar = simularApi([200, CONTAS], [200, { ...CONSULTA, ativo: true }]);
  render(<Acesso />);
  const consulta = await itemDe("consulta.demo");

  clicar("Reativar consulta.demo");

  expect(await consulta.findByText("Situação: Ativa")).toBeTruthy();
  expect(chamada(buscar, 1)).toEqual(["PATCH", "/api/usuarios/3", { ativo: true }]);
});

test("redefine a senha e não a mostra depois", async () => {
  const buscar = simularApi([200, CONTAS], [200, GESTAO]);
  render(<Acesso />);
  await itemDe("gestao.demo");

  clicar("Redefinir senha de gestao.demo");
  const campo = screen.getByLabelText<HTMLInputElement>("Nova senha");
  expect(campo.type).toBe("password");
  fireEvent.change(campo, { target: { value: "outra ficticia" } });
  clicar("Salvar senha");

  expect(await screen.findByText("Senha de gestao.demo redefinida.")).toBeTruthy();
  expect(chamada(buscar, 1)).toEqual(["PATCH", "/api/usuarios/2", { senha: "outra ficticia" }]);
  await waitFor(() => expect(screen.queryByLabelText("Nova senha")).toBeNull());
  clicar("Redefinir senha de gestao.demo");
  expect(screen.getByLabelText<HTMLInputElement>("Nova senha").value).toBe("");
});

test("sem permissão, mostra a mensagem da API sem lista nem formulário", async () => {
  simularApi([403, SEM_PERMISSAO]);
  render(<Acesso />);

  expect(await screen.findByText(SEM_PERMISSAO.mensagem)).toBeTruthy();
  expect(screen.queryByRole("list")).toBeNull();
  expect(screen.queryByRole("form")).toBeNull();
});

test("quem perde a permissão durante o uso deixa de ver a lista", async () => {
  simularApi([200, CONTAS], [403, SEM_PERMISSAO], [403, SEM_PERMISSAO]);
  render(<Acesso />);
  await itemDe("consulta.demo");

  clicar("Reativar consulta.demo");

  await waitFor(() => expect(screen.queryByRole("list")).toBeNull());
  expect(await screen.findByText(SEM_PERMISSAO.mensagem)).toBeTruthy();
});
