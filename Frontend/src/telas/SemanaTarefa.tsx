import { useEffect, useRef, useState, type FormEvent } from "react";

import { ErroDaApi, pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import { formatarData, hoje } from "./Semana.datas";
import estilos from "./Semana.module.css";

export type Tarefa = components["schemas"]["TarefaMatriz"];
type Alteracao = components["schemas"]["AlterarTarefa"];

type Props = {
  tarefa: Tarefa;
  objetivo?: string;
  podeEditar: boolean;
  aoMudar: (tarefa: Tarefa) => Promise<void>;
};

export function SemanaTarefa({ tarefa, objetivo, podeEditar, aoMudar }: Props) {
  const [envio, setEnvio] = useState<Alteracao | null>(null);
  const [falha, setFalha] = useState<{ alteracao: Alteracao; mensagem: string } | null>(null);
  const [editandoData, setEditandoData] = useState(false);
  const [prazo, setPrazo] = useState("");
  const [erroDoPrazo, setErroDoPrazo] = useState<string>();

  // Durante o envio, mostra a situação pedida. Na falha, `envio` some e vale a anterior.
  const concluida = (envio?.situacao ?? tarefa.situacao) === "concluida";
  const enviando = envio !== null;

  // O botão desativado perde o foco. Ao terminar, devolve a quem usa o teclado.
  const item = useRef<HTMLLIElement>(null);
  const enviou = useRef(false);
  useEffect(() => {
    if (enviou.current && !enviando && document.activeElement === document.body) {
      item.current?.querySelector("button")?.focus();
    }
    enviou.current = enviando;
  }, [enviando]);

  async function enviar(alteracao: Alteracao) {
    setEnvio(alteracao);
    setFalha(null);
    setErroDoPrazo(undefined);
    try {
      const nova = await pedir<Tarefa>(`/tarefas/${tarefa.id}`, { metodo: "PATCH", corpo: alteracao });
      setEditandoData(false);
      await aoMudar(nova);
    } catch (erro) {
      const { message } = erro as Error;
      if (erro instanceof ErroDaApi && erro.campo === "prazo") setErroDoPrazo(message);
      else setFalha({ alteracao, mensagem: message });
    } finally {
      setEnvio(null);
    }
  }

  function salvarData(evento: FormEvent) {
    evento.preventDefault();
    if (prazo) void enviar({ prazo });
    else setErroDoPrazo("Informe a nova data.");
  }

  return (
    <li ref={item} className={estilos.tarefa}>
      <p className={estilos.titulo}>{tarefa.titulo}</p>
      {objetivo && <p className={estilos.detalhe}>Objetivo: {objetivo}</p>}
      <p className={estilos.detalhe}>
        {tarefa.prazo ? `Prazo: ${formatarData(tarefa.prazo)}` : "Sem data"} · Situação:{" "}
        <strong>{concluida ? "Concluída" : "A fazer"}</strong>
      </p>
      {podeEditar && (
        <div className={estilos.acoes}>
          <Botao
            disabled={enviando}
            aria-label={`${concluida ? "Reabrir" : "Concluir"}: ${tarefa.titulo}`}
            onClick={() => enviar({ situacao: concluida ? "a_fazer" : "concluida" })}
          >
            {concluida ? "Reabrir" : "Concluir"}
          </Botao>
          {!concluida && (
            <Botao
              disabled={enviando}
              aria-expanded={editandoData}
              aria-label={`Nova data: ${tarefa.titulo}`}
              onClick={() => setEditandoData(!editandoData)}
            >
              Nova data
            </Botao>
          )}
        </div>
      )}
      {podeEditar && editandoData && !concluida && (
        <form className={estilos.formulario} onSubmit={salvarData} noValidate>
          <Campo
            rotulo="Nova data da tarefa"
            type="date"
            min={hoje()}
            value={prazo}
            erro={erroDoPrazo}
            disabled={enviando}
            onChange={(evento) => setPrazo(evento.target.value)}
          />
          <Botao type="submit" principal disabled={enviando}>
            {enviando ? "Salvando…" : "Salvar data"}
          </Botao>
        </form>
      )}
      {falha && (
        <AvisoDeErro mensagem={falha.mensagem} aoTentarDeNovo={() => enviar(falha.alteracao)} />
      )}
    </li>
  );
}
