import type { ComponentProps } from "react";

import estilos from "./Botao.module.css";

type Props = ComponentProps<"button"> & { principal?: boolean };

export function Botao({ principal = false, type = "button", ...resto }: Props) {
  const classes = principal ? `${estilos.botao} ${estilos.principal}` : estilos.botao;
  return <button {...resto} type={type} className={classes} />;
}
