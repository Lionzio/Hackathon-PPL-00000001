import type { ReactNode } from "react";

import estilos from "./Aviso.module.css";
import { Botao } from "./Botao";

export function Aviso({ children }: { children: ReactNode }) {
  return <div className={estilos.aviso}>{children}</div>;
}

export function AvisoDeErro({
  mensagem,
  aoTentarDeNovo,
}: {
  mensagem: string;
  aoTentarDeNovo: () => void;
}) {
  return (
    <div className={`${estilos.aviso} ${estilos.erro}`} role="alert">
      <p>{mensagem}</p>
      <Botao onClick={aoTentarDeNovo}>Tentar de novo</Botao>
    </div>
  );
}
