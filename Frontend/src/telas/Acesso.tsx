import { useEffect, useId, useRef, useState, type FormEvent } from "react";

import { pedir, type ErroDaApi } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { useConsulta } from "../api/useConsulta";
import { AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import estilos from "./Acesso.module.css";

type Papel = components["schemas"]["Papel"];

// Iguais ao contrato da BE-06. Trocar pelos tipos gerados depois de `npm run tipos`.
type Conta = { id: number; usuario: string; papel: Papel; ativo: boolean };
type NovaConta = { usuario: string; senha: string; papel: Papel };
type Mudanca = Partial<Pick<Conta, "papel" | "ativo"> & { senha: string }>;

type Falha = { mensagem: string; campo: string | null };
type Acao = "papel" | "senha" | "situacao";

const PAPEIS: { papel: Papel; nome: string; efeito: string }[] = [
  {
    papel: "administracao",
    nome: "Administração",
    efeito: "Faz tudo o que a Gestão faz, cuida das contas e vê a auditoria.",
  },
  {
    papel: "gestao",
    nome: "Gestão",
    efeito: "Altera o plano e as tarefas e lê e registra atas e relatórios. Não cuida das contas.",
  },
  {
    papel: "consulta",
    nome: "Consulta",
    efeito: "Vê o plano, as tarefas e o painel. Não altera nada e não lê atas nem relatórios.",
  },
];

const nomeDoPapel = (papel: Papel) => PAPEIS.find((item) => item.papel === papel)?.nome ?? papel;

function lerFalha(erro: unknown): Falha {
  const { message, campo } = erro as ErroDaApi;
  return { mensagem: message, campo };
}

function conferirSenha(senha: string): Falha | null {
  // Conta caracteres como a API, que vê um emoji como um só.
  const tamanho = [...senha].length;
  return tamanho >= 10 && tamanho <= 128
    ? null
    : { mensagem: "A senha precisa ter de 10 a 128 caracteres.", campo: "senha" };
}

export function Acesso() {
  const { estado, tentarDeNovo } = useConsulta<Conta[]>("/usuarios");

  return (
    <>
      <h1>Acesso</h1>
      {estado.situacao === "carregando" && <p role="status">Carregando…</p>}
      {estado.situacao === "erro" && (
        <AvisoDeErro mensagem={estado.mensagem} aoTentarDeNovo={tentarDeNovo} />
      )}
      {estado.situacao === "pronto" && (
        <Contas iniciais={estado.dados} aoPerderPermissao={tentarDeNovo} />
      )}
    </>
  );
}

function Contas({
  iniciais,
  aoPerderPermissao,
}: {
  iniciais: Conta[];
  aoPerderPermissao: () => void;
}) {
  const [contas, setContas] = useState(iniciais);
  const [anuncio, setAnuncio] = useState("");

  /** Envia a mudança. Se a pessoa perdeu o acesso, a nova busca mostra a recusa no lugar da tela. */
  async function enviar(metodo: "POST" | "PATCH", caminho: string, corpo: NovaConta | Mudanca) {
    setAnuncio("");
    try {
      return await pedir<Conta>(caminho, { metodo, corpo });
    } catch (erro) {
      if ((erro as ErroDaApi).codigo === "sem_permissao") aoPerderPermissao();
      throw erro;
    }
  }

  async function criar(nova: NovaConta) {
    const criada = await enviar("POST", "/usuarios", nova);
    setContas((atuais) => [...atuais, criada]);
    setAnuncio(`Conta ${criada.usuario} criada com o papel ${nomeDoPapel(criada.papel)}.`);
  }

  async function mudar(id: number, mudanca: Mudanca, descrever: (conta: Conta) => string) {
    const mudada = await enviar("PATCH", `/usuarios/${id}`, mudanca);
    setContas((atuais) => atuais.map((conta) => (conta.id === id ? mudada : conta)));
    setAnuncio(descrever(mudada));
  }

  return (
    <>
      <p>Cada conta tem um papel, que define o que ela pode ver e alterar.</p>
      <p role="status" className={estilos.anuncio}>
        {anuncio}
      </p>
      <h2>Contas</h2>
      <ul className={estilos.contas}>
        {contas.map((conta) => (
          <ItemDaConta key={conta.id} conta={conta} aoMudar={mudar} />
        ))}
      </ul>
      <FormularioDeConta aoCriar={criar} />
    </>
  );
}

function EscolhaDePapel({
  valor,
  aoEscolher,
  erro,
}: {
  valor: Papel;
  aoEscolher: (papel: Papel) => void;
  erro?: string;
}) {
  const id = useId();

  return (
    <fieldset className={estilos.papeis} aria-describedby={erro ? `${id}-erro` : undefined}>
      <legend>Papel</legend>
      {PAPEIS.map(({ papel, nome, efeito }) => (
        <div key={papel} className={estilos.papel}>
          <input
            type="radio"
            id={`${id}-${papel}`}
            name={id}
            checked={papel === valor}
            onChange={() => aoEscolher(papel)}
            aria-describedby={`${id}-${papel}-efeito`}
          />
          <div>
            <label htmlFor={`${id}-${papel}`}>{nome}</label>
            <p id={`${id}-${papel}-efeito`}>{efeito}</p>
          </div>
        </div>
      ))}
      {erro && (
        <p id={`${id}-erro`} className={estilos.erro} role="alert">
          {erro}
        </p>
      )}
    </fieldset>
  );
}

function FormularioDeConta({ aoCriar }: { aoCriar: (nova: NovaConta) => Promise<void> }) {
  const [usuario, setUsuario] = useState("");
  const [senha, setSenha] = useState("");
  const [papel, setPapel] = useState<Papel>("consulta");
  const [falha, setFalha] = useState<Falha | null>(null);
  const [enviando, setEnviando] = useState(false);
  const campoUsuario = useRef<HTMLInputElement>(null);
  const campoSenha = useRef<HTMLInputElement>(null);

  const erroDe = (campo: string) => (falha?.campo === campo ? falha.mensagem : undefined);
  const erroGeral = falha && !["usuario", "senha", "papel"].includes(falha.campo ?? "");

  function recusar(nova: Falha) {
    setFalha(nova);
    (nova.campo === "senha" ? campoSenha : campoUsuario).current?.focus();
  }

  async function enviar(evento: FormEvent) {
    evento.preventDefault();
    const nome = usuario.trim();
    if (!nome) return recusar({ mensagem: "Informe o usuário.", campo: "usuario" });
    const senhaInvalida = conferirSenha(senha);
    if (senhaInvalida) return recusar(senhaInvalida);

    setFalha(null);
    setEnviando(true);
    try {
      await aoCriar({ usuario: nome, senha, papel });
      setUsuario("");
      setPapel("consulta");
      campoUsuario.current?.focus();
    } catch (erro) {
      recusar(lerFalha(erro));
    } finally {
      setSenha("");
      setEnviando(false);
    }
  }

  return (
    <form className={estilos.quadro} onSubmit={enviar} noValidate aria-labelledby="nova-conta">
      <h2 id="nova-conta">Nova conta</h2>
      <Campo
        ref={campoUsuario}
        rotulo="Usuário"
        ajuda="Use a função, como gestao.eventos, e não o nome de uma pessoa."
        erro={erroDe("usuario")}
        value={usuario}
        onChange={(evento) => setUsuario(evento.target.value)}
        maxLength={120}
        autoComplete="off"
        autoCapitalize="none"
        spellCheck={false}
      />
      <Campo
        ref={campoSenha}
        type="password"
        rotulo="Senha"
        ajuda="De 10 a 128 caracteres. Ela não aparece depois de enviada."
        erro={erroDe("senha")}
        value={senha}
        onChange={(evento) => setSenha(evento.target.value)}
        autoComplete="new-password"
      />
      <EscolhaDePapel valor={papel} aoEscolher={setPapel} erro={erroDe("papel")} />
      {erroGeral && (
        <p className={estilos.erro} role="alert">
          {falha.mensagem}
        </p>
      )}
      <Botao type="submit" principal disabled={enviando}>
        {enviando ? "Criando…" : "Criar conta"}
      </Botao>
    </form>
  );
}

function ItemDaConta({
  conta,
  aoMudar,
}: {
  conta: Conta;
  aoMudar: (id: number, mudanca: Mudanca, descrever: (conta: Conta) => string) => Promise<void>;
}) {
  const [aberto, setAberto] = useState<Acao | null>(null);
  const [papel, setPapel] = useState(conta.papel);
  const [senha, setSenha] = useState("");
  const [falha, setFalha] = useState<Falha | null>(null);
  const [enviando, setEnviando] = useState(false);
  const quadro = useRef<HTMLFormElement>(null);
  const botoes = useRef<Partial<Record<Acao, HTMLButtonElement | null>>>({});
  const voltarPara = useRef<Acao | null>(null);

  // Ao abrir ou após uma recusa, o foco vai para o quadro. Ao fechar, volta ao botão de origem.
  useEffect(() => {
    if (enviando) return;
    if (aberto) {
      const alvo = quadro.current;
      (alvo?.querySelector<HTMLElement>("input:checked, input[type=password]") ?? alvo)?.focus();
    } else if (voltarPara.current) {
      botoes.current[voltarPara.current]?.focus();
      voltarPara.current = null;
    }
  }, [aberto, enviando, falha]);

  function abrir(acao: Acao) {
    setPapel(conta.papel);
    setSenha("");
    setFalha(null);
    setAberto(acao);
  }

  function fechar() {
    voltarPara.current = aberto;
    setSenha("");
    setFalha(null);
    setAberto(null);
  }

  async function enviar(acao: Acao, mudanca: Mudanca, descrever: (conta: Conta) => string) {
    voltarPara.current = acao;
    setFalha(null);
    setEnviando(true);
    try {
      await aoMudar(conta.id, mudanca, descrever);
      setAberto(null);
    } catch (erro) {
      setFalha(lerFalha(erro));
      setPapel(conta.papel);
    } finally {
      setSenha("");
      setEnviando(false);
    }
  }

  function confirmar(evento: FormEvent) {
    evento.preventDefault();
    if (aberto === "papel") {
      enviar("papel", { papel }, (nova) => `${nova.usuario} agora tem o papel ${nomeDoPapel(nova.papel)}.`);
    } else if (aberto === "senha") {
      const invalida = conferirSenha(senha);
      if (invalida) return setFalha(invalida);
      enviar("senha", { senha }, (nova) => `Senha de ${nova.usuario} redefinida.`);
    } else {
      enviar("situacao", { ativo: false }, (nova) => `Conta ${nova.usuario} desativada.`);
    }
  }

  const botaoDe = (acao: Acao) => ({
    ref: (botao: HTMLButtonElement | null) => {
      botoes.current[acao] = botao;
    },
    disabled: enviando,
  });
  const erroNaSenha = aberto === "senha" && falha?.campo === "senha";

  return (
    <li className={estilos.conta}>
      <h3>{conta.usuario}</h3>
      <p>Papel: {nomeDoPapel(conta.papel)}</p>
      <p>Situação: {conta.ativo ? "Ativa" : "Desativada"}</p>
      <div className={estilos.acoes}>
        <Botao
          {...botaoDe("papel")}
          aria-label={`Trocar papel de ${conta.usuario}`}
          aria-expanded={aberto === "papel"}
          onClick={() => abrir("papel")}
        >
          Trocar papel
        </Botao>
        <Botao
          {...botaoDe("senha")}
          aria-label={`Redefinir senha de ${conta.usuario}`}
          aria-expanded={aberto === "senha"}
          onClick={() => abrir("senha")}
        >
          Redefinir senha
        </Botao>
        {conta.ativo ? (
          <Botao
            {...botaoDe("situacao")}
            key="situacao"
            aria-label={`Desativar ${conta.usuario}`}
            aria-expanded={aberto === "situacao"}
            onClick={() => abrir("situacao")}
          >
            Desativar
          </Botao>
        ) : (
          <Botao
            {...botaoDe("situacao")}
            key="situacao"
            aria-label={`Reativar ${conta.usuario}`}
            onClick={() => {
              setAberto(null);
              enviar("situacao", { ativo: true }, (nova) => `Conta ${nova.usuario} reativada.`);
            }}
          >
            Reativar
          </Botao>
        )}
      </div>
      {aberto && (
        <form
          key={aberto}
          ref={quadro}
          tabIndex={-1}
          className={estilos.quadro}
          onSubmit={confirmar}
          noValidate
          aria-label={
            aberto === "papel"
              ? `Trocar papel de ${conta.usuario}`
              : aberto === "senha"
                ? `Redefinir senha de ${conta.usuario}`
                : `Desativar ${conta.usuario}? As sessões abertas dessa conta serão encerradas.`
          }
        >
          {aberto === "papel" && <EscolhaDePapel valor={papel} aoEscolher={setPapel} />}
          {aberto === "senha" && (
            <Campo
              type="password"
              rotulo="Nova senha"
              ajuda="De 10 a 128 caracteres. As sessões abertas dessa conta serão encerradas."
              erro={erroNaSenha ? falha.mensagem : undefined}
              value={senha}
              onChange={(evento) => setSenha(evento.target.value)}
              autoComplete="new-password"
            />
          )}
          {aberto === "situacao" && (
            <p>
              Desativar {conta.usuario}? As sessões abertas dessa conta serão encerradas. Ela não é
              excluída e pode ser reativada.
            </p>
          )}
          {falha && !erroNaSenha && (
            <p className={estilos.erro} role="alert">
              {falha.mensagem}
            </p>
          )}
          <div className={estilos.acoes}>
            <Botao
              type="submit"
              principal
              disabled={enviando || (aberto === "papel" && papel === conta.papel)}
            >
              {enviando
                ? "Enviando…"
                : { papel: "Salvar papel", senha: "Salvar senha", situacao: "Desativar conta" }[aberto]}
            </Botao>
            <Botao disabled={enviando} onClick={fechar}>
              Cancelar
            </Botao>
          </div>
        </form>
      )}
      {falha && !aberto && (
        <p className={estilos.erro} role="alert">
          {falha.mensagem}
        </p>
      )}
    </li>
  );
}
