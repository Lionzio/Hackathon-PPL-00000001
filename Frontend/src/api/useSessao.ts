import { useCallback, useEffect, useState } from "react";

import { ErroDaApi, pedir } from "./cliente";

// O OpenAPI local ainda não publica /sessao. O formato segue docs/spec.md.
export type Sessao = {
  usuario: string;
  papel: "administracao" | "gestao" | "consulta";
  permissoes: string[];
};

export type Credenciais = { usuario: string; senha: string };

type Estado =
  | { situacao: "verificando" }
  | { situacao: "sem_sessao"; aviso?: string }
  | { situacao: "indisponivel" }
  | { situacao: "autenticada"; sessao: Sessao };

export function useSessao() {
  const [estado, setEstado] = useState<Estado>({ situacao: "verificando" });
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    const controle = new AbortController();

    pedir<Sessao>("/sessao", { sinal: controle.signal })
      .then((sessao) => {
        if (!controle.signal.aborted) setEstado({ situacao: "autenticada", sessao });
      })
      .catch((erro: unknown) => {
        if (controle.signal.aborted) return;
        setEstado({
          situacao: erro instanceof ErroDaApi && erro.status === 401 ? "sem_sessao" : "indisponivel",
        });
      });

    return () => controle.abort();
  }, [tentativa]);

  async function entrar(credenciais: Credenciais) {
    const sessao = await pedir<Sessao>("/sessao", { metodo: "POST", corpo: credenciais });
    setEstado({ situacao: "autenticada", sessao });
  }

  async function sair() {
    try {
      await pedir("/sessao", { metodo: "DELETE", semCorpo: true });
    } catch (erro) {
      if (!(erro instanceof ErroDaApi && erro.status === 401)) throw erro;
    }
    setEstado({ situacao: "sem_sessao" });
  }

  const perderSessao = useCallback(() => {
    setEstado({ situacao: "sem_sessao", aviso: "Sua sessão terminou. Entre novamente." });
  }, []);

  function verificarNovamente() {
    setEstado({ situacao: "verificando" });
    setTentativa((atual) => atual + 1);
  }

  return { estado, entrar, sair, perderSessao, verificarNovamente };
}
