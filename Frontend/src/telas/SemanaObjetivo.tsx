import { useId, useState, type FormEvent } from "react";

import { ErroDaApi, pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { useConsulta } from "../api/useConsulta";
import { AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import { formatarData, hoje, segundaDaSemana, somarDias } from "./Semana.datas";
import estilos from "./Semana.module.css";
import { SemanaTarefa, type Tarefa } from "./SemanaTarefa";

type Objetivo = components["schemas"]["ObjetivoMatriz"];
type Modelo = components["schemas"]["ModeloResposta"];

type Props = {
  objetivo: Objetivo;
  podeGerar: boolean;
  podeEditar: boolean;
  aoGerar: () => Promise<void>;
  aoMudar: (tarefa: Tarefa) => Promise<void>;
};

/** Avanço do objetivo e o plano inteiro, por semana, ou o formulário para gerar o plano. */
export function SemanaObjetivo({ objetivo, podeGerar, podeEditar, aoGerar, aoMudar }: Props) {
  const [aberto, setAberto] = useState(false);
  const { concluidas, total } = objetivo.avanco;

  return (
    <li className={estilos.objetivo}>
      <h3>{objetivo.titulo}</h3>
      {objetivo.tarefas.length === 0 ? (
        <>
          <p>Sem plano de ação.</p>
          {podeGerar && (
            <GerarPlano
              objetivoId={objetivo.id}
              aoGerar={() => {
                setAberto(true);
                return aoGerar();
              }}
            />
          )}
        </>
      ) : (
        <>
          <p>
            {concluidas} de {total} {total === 1 ? "tarefa concluída" : "tarefas concluídas"}
          </p>
          <progress
            className={estilos.progresso}
            value={concluidas}
            max={total}
            aria-label={`Avanço: ${objetivo.titulo}`}
          />
          <Botao
            aria-expanded={aberto}
            aria-label={`${aberto ? "Ocultar" : "Ver"} plano completo: ${objetivo.titulo}`}
            onClick={() => setAberto(!aberto)}
          >
            {aberto ? "Ocultar" : "Ver"} plano completo
          </Botao>
          {aberto &&
            porSemana(objetivo.tarefas).map(({ inicio, tarefas }) => (
              <div key={inicio ?? "sem-data"} className={estilos.grupo}>
                <h4>
                  {inicio
                    ? `De ${formatarData(inicio)} a ${formatarData(somarDias(inicio, 6))}`
                    : "Sem data"}
                </h4>
                <ul className={estilos.lista}>
                  {tarefas.map((tarefa) => (
                    <SemanaTarefa
                      key={tarefa.id}
                      tarefa={tarefa}
                      podeEditar={podeEditar}
                      aoMudar={aoMudar}
                    />
                  ))}
                </ul>
              </div>
            ))}
        </>
      )}
    </li>
  );
}

/** Semanas em ordem de data, com as tarefas sem data no início (CA3.4). */
function porSemana(tarefas: Tarefa[]) {
  const ordenadas = [...tarefas].sort(
    (a, b) => (a.prazo ?? "").localeCompare(b.prazo ?? "") || a.id - b.id,
  );
  const grupos: { inicio: string | null; tarefas: Tarefa[] }[] = [];
  for (const tarefa of ordenadas) {
    const inicio = tarefa.prazo && segundaDaSemana(tarefa.prazo);
    const ultimo = grupos.at(-1);
    if (ultimo && ultimo.inicio === inicio) ultimo.tarefas.push(tarefa);
    else grupos.push({ inicio, tarefas: [tarefa] });
  }
  return grupos;
}

function quando(semanasAntes: number): string {
  if (semanasAntes === 0) return "no dia do evento";
  const semanas = Math.abs(semanasAntes);
  return `${semanas} ${semanas === 1 ? "semana" : "semanas"} ${semanasAntes > 0 ? "antes" : "depois"}`;
}

function GerarPlano({ objetivoId, aoGerar }: { objetivoId: number; aoGerar: () => Promise<void> }) {
  const { estado, tentarDeNovo } = useConsulta<Modelo[]>("/modelos");
  const idDoModelo = useId();
  const [escolhido, setEscolhido] = useState("");
  const [dataEvento, setDataEvento] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [falha, setFalha] = useState<string | null>(null);
  const [erroDaData, setErroDaData] = useState<string>();

  if (estado.situacao === "carregando") return <p role="status">Carregando modelos…</p>;
  if (estado.situacao === "erro") {
    return <AvisoDeErro mensagem={estado.mensagem} aoTentarDeNovo={tentarDeNovo} />;
  }
  if (estado.dados.length === 0) return <p>Nenhum modelo de plano disponível.</p>;

  const modelo = estado.dados.find(({ id }) => id === escolhido) ?? estado.dados[0];

  async function gerar() {
    setFalha(null);
    setErroDaData(undefined);
    if (!dataEvento) {
      setErroDaData("Informe a data do evento.");
      return;
    }
    setEnviando(true);
    try {
      await pedir(`/objetivos/${objetivoId}/plano-de-acao`, {
        metodo: "POST",
        corpo: { modelo_id: modelo.id, data_evento: dataEvento },
      });
      await aoGerar();
    } catch (erro) {
      const { codigo, campo, message } = erro as ErroDaApi;
      // Outra pessoa já gerou, ou a resposta anterior se perdeu: basta mostrar o plano salvo.
      if (codigo === "plano_ja_gerado") await aoGerar();
      else if (campo === "data_evento") setErroDaData(message);
      else setFalha(message);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form
      className={estilos.formulario}
      noValidate
      onSubmit={(evento: FormEvent) => {
        evento.preventDefault();
        void gerar();
      }}
    >
      <label className={estilos.rotulo} htmlFor={idDoModelo}>
        Modelo do plano
      </label>
      <select
        id={idDoModelo}
        className={estilos.selecao}
        value={modelo.id}
        disabled={enviando}
        onChange={(evento) => setEscolhido(evento.target.value)}
      >
        {estado.dados.map(({ id, nome }) => (
          <option key={id} value={id}>
            {nome}
          </option>
        ))}
      </select>
      <p className={estilos.rotulo}>Etapas deste modelo</p>
      <ol className={estilos.etapas}>
        {modelo.etapas.map((etapa) => (
          <li key={etapa.titulo}>
            <span>{etapa.titulo}</span>{" "}
            <span className={estilos.detalhe}>({quando(etapa.semanas_antes)})</span>
          </li>
        ))}
      </ol>
      <Campo
        rotulo="Data do evento"
        ajuda="As datas das tarefas são calculadas a partir dela."
        type="date"
        min={hoje()}
        value={dataEvento}
        erro={erroDaData}
        disabled={enviando}
        onChange={(evento) => setDataEvento(evento.target.value)}
      />
      <Botao type="submit" principal disabled={enviando}>
        {enviando ? "Gerando…" : "Gerar plano"}
      </Botao>
      {falha && <AvisoDeErro mensagem={falha} aoTentarDeNovo={gerar} />}
    </form>
  );
}
