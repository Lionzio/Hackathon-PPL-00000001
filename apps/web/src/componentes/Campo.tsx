import { useId, type ComponentProps } from "react";

import estilos from "./Campo.module.css";

type Props = ComponentProps<"input"> & { rotulo: string; ajuda?: string; erro?: string };

/** Campo com rótulo, ajuda e erro ligados para o leitor de tela. */
export function Campo({ rotulo, ajuda, erro, ...resto }: Props) {
  const id = useId();
  const idAjuda = ajuda ? `${id}-ajuda` : undefined;
  const idErro = erro ? `${id}-erro` : undefined;

  return (
    <div className={estilos.campo}>
      <label className={estilos.rotulo} htmlFor={id}>
        {rotulo}
      </label>
      {ajuda && (
        <p id={idAjuda} className={estilos.ajuda}>
          {ajuda}
        </p>
      )}
      <input
        {...resto}
        id={id}
        className={estilos.entrada}
        aria-invalid={Boolean(erro)}
        aria-describedby={[idAjuda, idErro].filter(Boolean).join(" ") || undefined}
      />
      {erro && (
        <p id={idErro} className={estilos.erro} role="alert">
          {erro}
        </p>
      )}
    </div>
  );
}
