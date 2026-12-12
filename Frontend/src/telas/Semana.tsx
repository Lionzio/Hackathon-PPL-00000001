import { useCallback, useEffect, useRef, useState } from "react";

import { pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { Aviso, AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { formatarData, somarDias } from "./Semana.datas";
import estilos from "./Semana.module.css";
import { SemanaObjetivo } from "./SemanaObjetivo";
import { SemanaTarefa, type Tarefa } from "./SemanaTarefa";

type Sessao = components["schemas"]["SessaoResposta"];
type Plano = components["schemas"]["PlanoMatriz"];
type SemanaDaApi = components["schemas"]["SemanaResposta"];
type Dados = { sessao: Sessao; plano: Plano; semana: SemanaDaApi };

const GRUPOS = [
  { chave: "reprogramar", nome: "Para reprogramar" },
  { chave: "atrasadas", nome: "Atrasadas" },
  { chave: "da_semana", nome: "Nesta semana" },
] as const;

export function Semana() {
  const [dados, setDados] = useState<Dados | null>(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState<string | null>(null);
  const [mensagem, setMensagem] = useState("");
  // Semana pedida por último; `null` é a atual. A numeração descarta respostas atrasadas.
  const inicio = useRef<string | null>(null);
  const pedido = useRef(0);

  const carregar = useCallback(async () => {
    const numero = ++pedido.current;
    setCarregando(true);
    setErro(null);
    try {
      const [sessao, plano, semana] = await Promise.all([
        pedir<Sessao>("/sessao"),
        pedir<Plano>("/plano"),
        pedir<SemanaDaApi>(inicio.current ? `/semana?inicio=${inicio.current}` : "/semana"),
      ]);
      if (numero === pedido.current) setDados({ sessao, plano, semana });
    } catch (falha) {
      if (numero === pedido.current) setErro((falha as Error).message);
    } finally {
      if (numero === pedido.current) setCarregando(false);
    }
  }, []);

  useEffect(() => {
    void carregar();
    return () => {
      pedido.current += 1;
    };
  }, [carregar]);

  // Os botões desativados durante a espera perdem o foco. Depois dela, ele volta ao mesmo
  // botão ou, se a tarefa saiu da semana, ao título da tela.
  const titulo = useRef<HTMLHeadingElement>(null);
  const ultimoFoco = useRef<HTMLElement | null>(null);
  useEffect(() => {
    if (carregando || !ultimoFoco.current || document.activeElement !== document.body) return;
    const destino = ultimoFoco.current.isConnected ? ultimoFoco.current : titulo.current;
    destino?.focus({ preventScroll: true });
  }, [carregando]);

  function irPara(novoInicio: string | null) {
    inicio.current = novoInicio;
    setMensagem("");
    void carregar();
  }

  function aoMudar(nova: Tarefa) {
    // Já está salvo: mostra a mudança mesmo que a atualização da tela falhe.
    setDados((atuais) => atuais && comTarefa(atuais, nova));
    setMensagem(`Mudança salva: ${nova.titulo}.`);
    return carregar();
  }

  return (
    <div
      onFocus={(evento) => {
        ultimoFoco.current = evento.target;
      }}
    >
      <h1 ref={titulo} tabIndex={-1}>
        Semana
      </h1>
      <p role="status" className={estilos.estado}>
        {carregando ? "Carregando…" : mensagem}
      </p>
      {erro && <AvisoDeErro mensagem={erro} aoTentarDeNovo={carregar} />}
      {dados && (
        <Conteudo
          dados={dados}
          carregando={carregando}
          irPara={irPara}
          aoGerar={carregar}
          aoMudar={aoMudar}
        />
      )}
    </div>
  );
}

function comTarefa(dados: Dados, nova: Tarefa): Dados {
  const trocar = <T extends Tarefa>(tarefas: T[]) =>
    tarefas.map((tarefa) => (tarefa.id === nova.id ? { ...tarefa, ...nova } : tarefa) as T);
  const { plano, semana } = dados;
  return {
    ...dados,
    plano: {
      ...plano,
      objetivos: plano.objetivos.map((objetivo) => ({
        ...objetivo,
        tarefas: trocar(objetivo.tarefas),
      })),
    },
    semana: {
      ...semana,
      reprogramar: trocar(semana.reprogramar),
      atrasadas: trocar(semana.atrasadas),
      da_semana: trocar(semana.da_semana),
    },
  };
}

type PropsDoConteudo = {
  dados: Dados;
  carregando: boolean;
  irPara: (inicio: string | null) => void;
  aoGerar: () => Promise<void>;
  aoMudar: (tarefa: Tarefa) => Promise<void>;
};

function Conteudo({ dados, carregando, irPara, aoGerar, aoMudar }: PropsDoConteudo) {
  const { sessao, plano, semana } = dados;
  const { objetivos } = plano;
  const podeGerar = sessao.permissoes.includes("plano:editar");
  const podeEditar = sessao.permissoes.includes("tarefas:editar");

  if (objetivos.length === 0) {
    return (
      <Aviso>
        <p>Ainda não há objetivos no plano.</p>
        <p>
          {podeGerar
            ? "Responda às perguntas da tela Entrevista, no menu, para criar o primeiro."
            : "As tarefas aparecerão aqui depois que a gestão responder à entrevista."}
        </p>
      </Aviso>
    );
  }

  const temTarefas = objetivos.some(({ tarefas }) => tarefas.length > 0);

  return (
    <>
      {temTarefas && (
        <section aria-labelledby="periodo" className={estilos.secao}>
          <h2 id="periodo">
            De {formatarData(semana.inicio)} a {formatarData(semana.fim)}
          </h2>
          <div className={estilos.acoes}>
            <Botao disabled={carregando} onClick={() => irPara(somarDias(semana.inicio, -7))}>
              Semana anterior
            </Botao>
            <Botao disabled={carregando} onClick={() => irPara(null)}>
              Semana atual
            </Botao>
            <Botao disabled={carregando} onClick={() => irPara(somarDias(semana.inicio, 7))}>
              Próxima semana
            </Botao>
          </div>
          {GRUPOS.map(({ chave, nome }) => {
            const tarefas = semana[chave];
            if (tarefas.length === 0 && chave !== "da_semana") return null;
            return (
              <section key={chave} aria-labelledby={chave} className={estilos.grupo}>
                <h3 id={chave}>{nome}</h3>
                {tarefas.length === 0 ? (
                  <p>Não há tarefas com prazo nesta semana.</p>
                ) : (
                  <ul className={estilos.lista}>
                    {tarefas.map((tarefa) => (
                      <SemanaTarefa
                        key={tarefa.id}
                        tarefa={tarefa}
                        objetivo={objetivos.find(({ id }) => id === tarefa.objetivo_id)?.titulo}
                        podeEditar={podeEditar}
                        aoMudar={aoMudar}
                      />
                    ))}
                  </ul>
                )}
              </section>
            );
          })}
        </section>
      )}
      <section aria-labelledby="avanco" className={estilos.secao}>
        <h2 id="avanco">Avanço por objetivo</h2>
        <ul className={estilos.lista}>
          {objetivos.map((objetivo) => (
            <SemanaObjetivo
              key={objetivo.id}
              objetivo={objetivo}
              podeGerar={podeGerar}
              podeEditar={podeEditar}
              aoGerar={aoGerar}
              aoMudar={aoMudar}
            />
          ))}
        </ul>
      </section>
    </>
  );
}
