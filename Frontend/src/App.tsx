import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";

import estilos from "./App.module.css";
import { aoPerderSessao } from "./api/cliente";
import { useSessao, type Sessao } from "./api/useSessao";
import { Aviso } from "./componentes/Aviso";
import { Botao } from "./componentes/Botao";
import { Acesso } from "./telas/Acesso";
import { Assistente } from "./telas/Assistente";
import { Entrevista } from "./telas/Entrevista";
import { Login } from "./telas/Login";
import { Matriz } from "./telas/Matriz";
import { Painel } from "./telas/Painel";
import { Semana } from "./telas/Semana";

const TELAS = [
  { nome: "Entrevista", permissao: "plano:editar", Tela: Entrevista },
  { nome: "Matriz", permissao: "plano:ler", Tela: Matriz },
  { nome: "Semana", permissao: "plano:ler", Tela: Semana },
  { nome: "Painel", permissao: "plano:ler", Tela: Painel },
  { nome: "Assistente", permissao: "assistente:usar", Tela: Assistente },
  { nome: "Acesso", permissao: "usuarios:gerir", Tela: Acesso },
];

const PAPEIS: Record<Sessao["papel"], string> = {
  administracao: "Administração",
  gestao: "Gestão",
  consulta: "Consulta",
};

function Cabecalho({ children }: { children?: ReactNode }) {
  return (
    <header className={estilos.topo}>
      <div className={estilos.conteudo}>
        <p className={estilos.marca}>Planejamento da ONG</p>
        {children}
      </div>
    </header>
  );
}

function AreaAutenticada({ sessao, aoSair, aoPerder }: {
  sessao: Sessao;
  aoSair: () => Promise<void>;
  aoPerder: () => void;
}) {
  const telas = TELAS.filter((tela) => sessao.permissoes.includes(tela.permissao));
  const [selecionada, selecionar] = useState("");
  const atual = telas.find((tela) => tela.nome === selecionada) ?? telas[0];
  const [saindo, setSaindo] = useState(false);
  const [erroAoSair, setErroAoSair] = useState(false);
  const principal = useRef<HTMLElement>(null);

  useLayoutEffect(() => aoPerderSessao(() => aoPerder()), [aoPerder]);
  useEffect(() => { principal.current?.focus(); }, [atual]);

  async function sair() {
    setSaindo(true);
    setErroAoSair(false);
    try {
      await aoSair();
    } catch {
      setErroAoSair(true);
    } finally {
      setSaindo(false);
    }
  }

  return (
    <>
      <Cabecalho>
        <div className={estilos.sessao}>
          <p>{sessao.usuario} · {PAPEIS[sessao.papel]}</p>
          <Botao onClick={sair} disabled={saindo}>{saindo ? "Saindo…" : "Sair"}</Botao>
        </div>
        {erroAoSair && <p role="alert">Não foi possível sair. Tente novamente.</p>}
        {telas.length > 0 && (
          <nav className={estilos.navegacao} aria-label="Principal">
            {telas.map((tela) => (
              <button
                key={tela.nome}
                type="button"
                className={estilos.aba}
                aria-current={tela === atual ? "page" : undefined}
                onClick={() => selecionar(tela.nome)}
                disabled={saindo}
              >
                {tela.nome}
              </button>
            ))}
          </nav>
        )}
      </Cabecalho>
      <main className={estilos.principal} ref={principal} tabIndex={-1}>
        {atual?.Tela ? <atual.Tela /> : (
          <>
            <h1>{atual?.nome ?? "Planejamento"}</h1>
            <Aviso>{atual ? "Esta tela está em construção." : "Sua conta não tem acesso a nenhuma tela."}</Aviso>
          </>
        )}
      </main>
    </>
  );
}

export function App() {
  const { estado, entrar, sair, perderSessao, verificarNovamente } = useSessao();

  if (estado.situacao === "autenticada") {
    return <AreaAutenticada sessao={estado.sessao} aoSair={sair} aoPerder={perderSessao} />;
  }

  return (
    <>
      <Cabecalho />
      <main className={estilos.principal}>
        {estado.situacao === "verificando" ? <p role="status">Verificando sua sessão…</p> : (
          <Login
            aoEntrar={entrar}
            aviso={estado.situacao === "sem_sessao" ? estado.aviso : undefined}
            aoVerificarNovamente={estado.situacao === "indisponivel" ? verificarNovamente : undefined}
          />
        )}
      </main>
    </>
  );
}
