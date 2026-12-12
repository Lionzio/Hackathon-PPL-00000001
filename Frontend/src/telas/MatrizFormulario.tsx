import { useState, type FormEvent } from "react";

import { ErroDaApi } from "../api/cliente";
import { AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import estilos from "./Matriz.module.css";

export type CampoDaMatriz = { nome: string; rotulo: string; ajuda?: string; tipo?: "text" | "date" };

type Props = {
  titulo: string;
  campos: CampoDaMatriz[];
  iniciais?: Record<string, string | null>;
  /** Envia os valores e fecha o formulário. Se falhar, o texto digitado permanece. */
  aoSalvar: (valores: Record<string, string>) => Promise<void>;
  aoCancelar: () => void;
};

export function MatrizFormulario({ titulo, campos, iniciais = {}, aoSalvar, aoCancelar }: Props) {
  const [valores, setValores] = useState<Record<string, string>>(() =>
    Object.fromEntries(campos.map(({ nome }) => [nome, iniciais[nome] ?? ""])),
  );
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<ErroDaApi | null>(null);

  async function salvar() {
    setEnviando(true);
    setErro(null);
    try {
      await aoSalvar(valores);
    } catch (falha) {
      setErro(
        falha instanceof ErroDaApi
          ? falha
          : new ErroDaApi({ codigo: "inesperado", mensagem: "Não foi possível salvar. Tente de novo.", campo: null }),
      );
      setEnviando(false);
    }
  }

  function enviar(evento: FormEvent) {
    evento.preventDefault();
    if (!enviando) void salvar();
  }

  const erroGeral = erro && !campos.some(({ nome }) => nome === erro.campo) ? erro : null;

  return (
    <form className={estilos.formulario} aria-label={titulo} aria-busy={enviando} onSubmit={enviar}>
      {campos.map(({ nome, rotulo, ajuda, tipo = "text" }, indice) => (
        <Campo
          key={nome}
          type={tipo}
          rotulo={rotulo}
          ajuda={ajuda}
          autoFocus={indice === 0}
          autoComplete="off"
          readOnly={enviando}
          value={valores[nome]}
          erro={erro?.campo === nome ? erro.message : undefined}
          onChange={(evento) => setValores({ ...valores, [nome]: evento.target.value })}
        />
      ))}
      {erroGeral?.codigo === "sem_resposta" && (
        <AvisoDeErro mensagem={erroGeral.message} aoTentarDeNovo={() => void salvar()} />
      )}
      {erroGeral && erroGeral.codigo !== "sem_resposta" && (
        <p className={estilos.erro} role="alert">
          {erroGeral.message}
        </p>
      )}
      <div className={estilos.acoes}>
        <Botao type="submit" principal disabled={enviando}>
          {enviando ? "Salvando…" : "Salvar"}
        </Botao>
        <Botao onClick={aoCancelar} disabled={enviando}>
          Cancelar
        </Botao>
      </div>
    </form>
  );
}
