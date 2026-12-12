import { useRef, useState, type FormEvent } from "react";

import { ErroDaApi, pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { Aviso, AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import estilos from "./Assistente.module.css";

type Resposta = components["schemas"]["AssistenteResposta"];

const EXEMPLOS = [
  "O que preciso fazer nesta semana?",
  "O que falta nas metas?",
  "Quantos atendimentos já registramos?",
];

const TIPOS: Record<Resposta["fontes"][number]["tipo"], string> = {
  meta: "Meta",
  tarefa: "Tarefa",
  objetivo: "Objetivo",
  registro: "Registro",
  painel: "Painel",
};

const ORIGENS: Record<Resposta["origem"], string> = {
  groq: "Groq (IA)",
  gemini: "Gemini (IA)",
  sistema: "Sistema, sem IA",
};

type Estado =
  | { situacao: "inicio" }
  | { situacao: "respondendo" }
  | { situacao: "erro"; mensagem: string; noCampo: boolean }
  | { situacao: "pronto"; pergunta: string; resposta: Resposta };

export function Assistente() {
  const [pergunta, setPergunta] = useState("");
  const [estado, setEstado] = useState<Estado>({ situacao: "inicio" });
  const [jaPerguntou, setJaPerguntou] = useState(false);
  const campo = useRef<HTMLInputElement>(null);
  const respondendo = estado.situacao === "respondendo";

  async function perguntar() {
    if (respondendo) return;
    setEstado({ situacao: "respondendo" });
    try {
      const resposta = await pedir<Resposta>("/assistente", { metodo: "POST", corpo: { pergunta } });
      setEstado({ situacao: "pronto", pergunta, resposta });
      setJaPerguntou(true);
    } catch (erro) {
      setEstado({
        situacao: "erro",
        mensagem: (erro as Error).message,
        noCampo: erro instanceof ErroDaApi && erro.campo === "pergunta",
      });
    }
  }

  function enviar(evento: FormEvent) {
    evento.preventDefault();
    void perguntar();
  }

  function usarExemplo(exemplo: string) {
    setPergunta(exemplo);
    campo.current?.focus();
  }

  function tentarDeNovo() {
    // O aviso some ao tentar; sem isto, quem usa teclado perderia o foco.
    campo.current?.focus();
    void perguntar();
  }

  return (
    <>
      <h1>Assistente</h1>
      <p>O assistente só consulta o plano e os registros: não altera nada e não guarda o histórico.</p>
      <Aviso>
        <p>
          A pergunta e trechos do plano podem ser enviados a um serviço de IA. Não escreva nomes,
          contatos nem informações de saúde.
        </p>
      </Aviso>

      <form className={estilos.formulario} onSubmit={enviar}>
        <Campo
          ref={campo}
          rotulo="Sua pergunta"
          ajuda="Use até 500 caracteres."
          autoComplete="off"
          value={pergunta}
          onChange={(evento) => setPergunta(evento.target.value)}
          erro={estado.situacao === "erro" && estado.noCampo ? estado.mensagem : undefined}
        />
        <Botao type="submit" principal disabled={respondendo}>
          Perguntar
        </Botao>
      </form>

      {!jaPerguntou && (
        <section aria-labelledby="exemplos">
          <h2 id="exemplos">Exemplos de perguntas</h2>
          <ul className={estilos.exemplos}>
            {EXEMPLOS.map((exemplo) => (
              <li key={exemplo}>
                <Botao onClick={() => usarExemplo(exemplo)}>{exemplo}</Botao>
              </li>
            ))}
          </ul>
        </section>
      )}

      {estado.situacao === "erro" && !estado.noCampo && (
        <AvisoDeErro mensagem={estado.mensagem} aoTentarDeNovo={tentarDeNovo} />
      )}

      {/* A região existe desde o início para o leitor de tela anunciar o que entrar nela. */}
      <div role="status">
        {respondendo && <p>Respondendo… Isso pode levar alguns segundos.</p>}
        {estado.situacao === "pronto" && (
          <Conteudo pergunta={estado.pergunta} resposta={estado.resposta} />
        )}
      </div>
      {estado.situacao === "pronto" && <Avaliacao key={estado.resposta.id} id={estado.resposta.id} />}
    </>
  );
}

function Conteudo({ pergunta, resposta }: { pergunta: string; resposta: Resposta }) {
  return (
    <section className={estilos.resposta}>
      <h2>Resposta</h2>
      <p className={estilos.pergunta}>Você perguntou: {pergunta}</p>
      <p className={estilos.texto}>{resposta.resposta}</p>
      {resposta.fontes.length > 0 && (
        <>
          <h3>Fontes</h3>
          <ul className={estilos.fontes}>
            {resposta.fontes.map((fonte) => (
              <li key={`${fonte.tipo}-${fonte.id}`}>
                {TIPOS[fonte.tipo]}: {fonte.titulo}
              </li>
            ))}
          </ul>
        </>
      )}
      <p>Origem: {ORIGENS[resposta.origem]}</p>
      <p className={estilos.conferir}>Confira a resposta antes de usar.</p>
    </section>
  );
}

function Avaliacao({ id }: { id: number }) {
  const [marcada, setMarcada] = useState<boolean | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [falha, setFalha] = useState<{ util: boolean; mensagem: string } | null>(null);

  async function avaliar(util: boolean) {
    setEnviando(true);
    setFalha(null);
    try {
      await pedir<void>(`/assistente/${id}/avaliacao`, { metodo: "POST", corpo: { util } });
      setMarcada(util);
    } catch (erro) {
      setFalha({ util, mensagem: (erro as Error).message });
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section aria-labelledby="avaliacao">
      <h2 id="avaliacao">Esta resposta foi útil?</h2>
      <div className={estilos.avaliacao}>
        <Botao disabled={enviando} aria-pressed={marcada === true} onClick={() => avaliar(true)}>
          Útil
        </Botao>
        <Botao disabled={enviando} aria-pressed={marcada === false} onClick={() => avaliar(false)}>
          Não útil
        </Botao>
      </div>
      <p role="status">
        {marcada !== null && `Você marcou esta resposta como ${marcada ? "útil" : "não útil"}.`}
      </p>
      {falha && (
        <AvisoDeErro mensagem={falha.mensagem} aoTentarDeNovo={() => avaliar(falha.util)} />
      )}
    </section>
  );
}
