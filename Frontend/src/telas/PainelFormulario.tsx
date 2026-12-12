import { useEffect, useId, useRef, useState, type FormEvent } from "react";

import { ErroDaApi, pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { Aviso, AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import campoEstilos from "../componentes/Campo.module.css";
import estilos from "./Painel.module.css";

type Entrada = components["schemas"]["EntradaDeAta"] | components["schemas"]["EntradaDeAtendimento"];
export type Tipo = Entrada["tipo"];

const CAMPOS: Record<Tipo, string[]> = {
  ata: ["data", "texto"],
  atendimento: ["data", "atividade", "total"],
};
const MAIOR_TOTAL = 2_147_483_647;

/** Hoje no relógio da pessoa. `toISOString` daria o dia em UTC. */
function hoje() {
  const agora = new Date();
  const dois = (valor: number) => String(valor).padStart(2, "0");
  return `${agora.getFullYear()}-${dois(agora.getMonth() + 1)}-${dois(agora.getDate())}`;
}

/** Só algarismos: "1,5", "-1", "dez" e vazio não viram número (RN19). */
function lerTotal(digitado: string) {
  const limpo = digitado.trim();
  return /^[0-9]+$/.test(limpo) && Number(limpo) <= MAIOR_TOTAL ? Number(limpo) : null;
}

export function PainelFormulario({ aoSalvar }: { aoSalvar: (tipo: Tipo) => void }) {
  const [tipo, setTipo] = useState<Tipo>("ata");
  const [data, setData] = useState(hoje);
  const [texto, setTexto] = useState("");
  const [atividade, setAtividade] = useState("");
  const [total, setTotal] = useState("");
  const [erro, setErro] = useState<{ campo: string | null; mensagem: string } | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [salvo, setSalvo] = useState("");
  const formulario = useRef<HTMLFormElement>(null);

  // O navegador tira o foco do botão desativado. Ao fim do envio, ele volta para lá.
  useEffect(() => {
    if (!enviando) return;
    return () => {
      if (document.activeElement === document.body) {
        formulario.current?.querySelector<HTMLElement>('[type="submit"]')?.focus();
      }
    };
  }, [enviando]);

  useEffect(() => {
    if (erro?.campo) formulario.current?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus();
  }, [erro]);

  function trocarTipo(novo: Tipo) {
    setTipo(novo);
    setErro(null);
    setSalvo("");
  }

  async function enviar() {
    setErro(null);
    setSalvo("");
    let corpo: Entrada;
    if (tipo === "ata") {
      corpo = { tipo, data, texto };
    } else {
      const numero = lerTotal(total);
      if (numero === null) {
        setErro({ campo: "total", mensagem: "Informe um número inteiro, de zero em diante, só com algarismos." });
        return;
      }
      corpo = { tipo, data, atividade, total: numero };
    }

    setEnviando(true);
    try {
      await pedir("/registros", { metodo: "POST", corpo });
    } catch (falha) {
      const campo = falha instanceof ErroDaApi ? falha.campo : null;
      setErro({
        campo: campo && CAMPOS[tipo].includes(campo) ? campo : null,
        mensagem: (falha as Error).message,
      });
      return;
    } finally {
      setEnviando(false);
    }
    setTexto("");
    setAtividade("");
    setTotal("");
    setSalvo(tipo === "ata" ? "Ata registrada." : "Atendimento registrado.");
    aoSalvar(tipo);
  }

  function aoEnviar(evento: FormEvent) {
    evento.preventDefault();
    if (!enviando) void enviar();
  }

  const erroDe = (campo: string) => (erro?.campo === campo ? erro.mensagem : undefined);

  return (
    <section aria-labelledby="painel-registrar">
      <h2 id="painel-registrar">Registrar</h2>
      <form ref={formulario} className={estilos.cartao} onSubmit={aoEnviar} noValidate>
        <fieldset className={estilos.tipos} disabled={enviando}>
          <legend>O que você quer registrar?</legend>
          <label>
            <input type="radio" name="tipo" checked={tipo === "ata"} onChange={() => trocarTipo("ata")} />
            Ata de reunião
          </label>
          <label>
            <input
              type="radio"
              name="tipo"
              checked={tipo === "atendimento"}
              onChange={() => trocarTipo("atendimento")}
            />
            Atendimento
          </label>
        </fieldset>
        <div className={estilos.espaco}>
          <Aviso>
            <p>Não escreva nomes nem informações de saúde de crianças ou famílias.</p>
          </Aviso>
        </div>
        <Campo
          rotulo="Data"
          type="date"
          max={hoje()}
          value={data}
          onChange={(evento) => setData(evento.target.value)}
          erro={erroDe("data")}
        />
        {tipo === "ata" ? (
          <CampoLongo rotulo="Texto da ata" valor={texto} aoMudar={setTexto} erro={erroDe("texto")} />
        ) : (
          <>
            <Campo
              rotulo="Atividade"
              value={atividade}
              onChange={(evento) => setAtividade(evento.target.value)}
              erro={erroDe("atividade")}
            />
            <Campo
              rotulo="Total de atendimentos"
              ajuda="Só números inteiros, como 18."
              inputMode="numeric"
              autoComplete="off"
              value={total}
              onChange={(evento) => setTotal(evento.target.value)}
              erro={erroDe("total")}
            />
          </>
        )}
        {erro && !erro.campo && (
          <div className={estilos.espaco}>
            <AvisoDeErro mensagem={erro.mensagem} aoTentarDeNovo={() => void enviar()} />
          </div>
        )}
        <Botao principal type="submit" disabled={enviando}>
          {enviando ? "Salvando…" : tipo === "ata" ? "Registrar ata" : "Registrar atendimento"}
        </Botao>
        <p role="status" className={estilos.salvo}>
          {salvo}
        </p>
      </form>
    </section>
  );
}

/** O mesmo desenho de `Campo`, com várias linhas. */
function CampoLongo({
  rotulo,
  valor,
  aoMudar,
  erro,
}: {
  rotulo: string;
  valor: string;
  aoMudar: (valor: string) => void;
  erro?: string;
}) {
  const id = useId();
  return (
    <div className={campoEstilos.campo}>
      <label className={campoEstilos.rotulo} htmlFor={id}>
        {rotulo}
      </label>
      <textarea
        id={id}
        rows={4}
        className={campoEstilos.entrada}
        value={valor}
        onChange={(evento) => aoMudar(evento.target.value)}
        aria-invalid={Boolean(erro)}
        aria-describedby={erro ? `${id}-erro` : undefined}
      />
      {erro && (
        <p id={`${id}-erro`} className={campoEstilos.erro} role="alert">
          {erro}
        </p>
      )}
    </div>
  );
}
