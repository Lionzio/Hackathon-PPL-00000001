import { useCallback, useEffect, useState } from "react";

import { pedir } from "./cliente";

type Estado<T> =
  | { situacao: "carregando" }
  | { situacao: "erro"; mensagem: string }
  | { situacao: "pronto"; dados: T };

/** Busca um recurso ao abrir a tela e permite tentar de novo. */
export function useConsulta<T>(caminho: string) {
  const [estado, setEstado] = useState<Estado<T>>({ situacao: "carregando" });
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    const controle = new AbortController();
    setEstado({ situacao: "carregando" });
    pedir<T>(caminho, { sinal: controle.signal })
      .then((dados) => setEstado({ situacao: "pronto", dados }))
      .catch((erro: Error) => {
        if (!controle.signal.aborted) setEstado({ situacao: "erro", mensagem: erro.message });
      });
    return () => controle.abort();
  }, [caminho, tentativa]);

  const tentarDeNovo = useCallback(() => setTentativa((atual) => atual + 1), []);

  return { estado, tentarDeNovo };
}
