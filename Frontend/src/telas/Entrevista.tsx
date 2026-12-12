import { useEffect, useRef, useState, type FormEvent } from "react";

import { ErroDaApi, pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { useConsulta } from "../api/useConsulta";
import { AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import estilos from "./Entrevista.module.css";

const PERGUNTAS = [
  { id: "missao", rotulo: "Por que a organização existe?", ajuda: "Diga quem ela ajuda e como.", pulavel: false },
  { id: "visao", rotulo: "Como vocês querem que a organização esteja daqui a alguns anos?", ajuda: "Imagine o que terá mudado.", pulavel: false },
  { id: "objetivo", rotulo: "Qual é o resultado mais importante a buscar agora?", ajuda: "Escolha um só. Outros podem ser incluídos depois.", pulavel: false },
  { id: "meta", rotulo: "O que precisa acontecer para esse resultado ser alcançado?", ajuda: "Exemplo: realizar uma feira artesanal.", pulavel: false },
  { id: "medida", rotulo: "Como vocês vão saber que deu certo?", ajuda: "Exemplo: número de expositores.", pulavel: true },
  { id: "prazo", rotulo: "Até quando isso deve acontecer?", ajuda: "Escolha uma data.", pulavel: true },
  { id: "responsavel", rotulo: "Quem cuida disso?", ajuda: "Informe a função, não o nome da pessoa.", pulavel: true },
] as const;

type PerguntaId = (typeof PERGUNTAS)[number]["id"];
type Plano = components["schemas"]["PlanoMatriz"];
type Resposta = components["schemas"]["RespostaTexto"];

function respostasDoPlano(plano: Plano): Record<PerguntaId, string | null> {
  const objetivo = plano.objetivos[0];
  const meta = objetivo?.metas[0];

  return {
    missao: plano.missao,
    visao: plano.visao,
    objetivo: objetivo?.titulo ?? null,
    meta: meta?.descricao ?? null,
    medida: meta?.medida ?? null,
    prazo: meta?.prazo ?? null,
    responsavel: meta?.responsavel ?? null,
  };
}

function indiceDaProxima(plano: Plano) {
  if (plano.proxima_pergunta === null) return PERGUNTAS.length;
  return PERGUNTAS.findIndex(({ id }) => id === plano.proxima_pergunta);
}

function Perguntas({ planoInicial, aoRecarregar }: { planoInicial: Plano; aoRecarregar: () => void }) {
  const [plano, setPlano] = useState(planoInicial);
  const [revisao, setRevisao] = useState<number | null>(null);
  const [rascunhos, setRascunhos] = useState<Partial<Record<PerguntaId, string>>>({});
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<{ mensagem: string; noCampo: boolean } | null>(null);
  const campo = useRef<HTMLInputElement>(null);
  const conclusao = useRef<HTMLHeadingElement>(null);

  const indiceProxima = indiceDaProxima(plano);
  const indice = revisao ?? indiceProxima;
  const pergunta = PERGUNTAS[indice];
  const respostas = respostasDoPlano(plano);
  const anterior = PERGUNTAS.slice(0, indice).map(({ id }) => respostas[id] !== null).lastIndexOf(true);
  const rascunho = pergunta ? (rascunhos[pergunta.id] ?? respostas[pergunta.id] ?? "") : "";

  useEffect(() => {
    if (pergunta) campo.current?.focus();
    else conclusao.current?.focus();
  }, [pergunta]);

  useEffect(() => {
    if (erro?.noCampo) campo.current?.focus();
  }, [erro]);

  async function salvar(resposta: Resposta["resposta"]) {
    if (!pergunta || enviando) return;

    setErro(null);
    setEnviando(true);
    try {
      const corpo: Resposta = { resposta };
      const atualizado = await pedir<Plano>(`/entrevista/${pergunta.id}`, { metodo: "PUT", corpo });
      const salvas = respostasDoPlano(atualizado);
      const proxima = indiceDaProxima(atualizado);
      const proximaEmRevisao = PERGUNTAS.findIndex(({ id }, posicao) => (
        posicao > indice && posicao < proxima && salvas[id] !== null
      ));

      setPlano(atualizado);
      setRevisao(proximaEmRevisao < 0 ? null : proximaEmRevisao);
      setRascunhos((atuais) => {
        const restantes = { ...atuais };
        delete restantes[pergunta.id];
        return restantes;
      });
    } catch (falha) {
      setErro(falha instanceof ErroDaApi
        ? { mensagem: falha.message, noCampo: falha.campo === "resposta" }
        : { mensagem: "Não foi possível salvar. Tente novamente.", noCampo: false });
    } finally {
      setEnviando(false);
    }
  }

  function avancar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    void salvar(rascunho);
  }

  function voltar() {
    setErro(null);
    setRevisao(anterior);
  }

  if (indiceProxima < 0) {
    return <AvisoDeErro mensagem="Não foi possível identificar a próxima pergunta." aoTentarDeNovo={aoRecarregar} />;
  }

  if (!pergunta) {
    return (
      <section className={estilos.painel} aria-labelledby="entrevista-concluida">
        <h2 id="entrevista-concluida" ref={conclusao} tabIndex={-1}>Entrevista concluída</h2>
        <p>Abra a Matriz para conferir o plano e completar o que falta nas metas.</p>
        {anterior >= 0 && <Botao onClick={voltar}>Voltar</Botao>}
      </section>
    );
  }

  return (
    <form className={estilos.painel} onSubmit={avancar}>
      <p className={estilos.progresso} role="status">Pergunta {indice + 1} de {PERGUNTAS.length}</p>
      <Campo
        key={pergunta.id}
        ref={campo}
        rotulo={pergunta.rotulo}
        ajuda={pergunta.ajuda}
        erro={erro?.noCampo ? erro.mensagem : undefined}
        name={pergunta.id}
        type={pergunta.id === "prazo" ? "date" : "text"}
        value={rascunho}
        aria-required={!pergunta.pulavel}
        onChange={(evento) => {
          const valor = evento.target.value;
          setRascunhos((atuais) => ({ ...atuais, [pergunta.id]: valor }));
          setErro(null);
        }}
        disabled={enviando}
      />
      {erro && !erro.noCampo && <p className={estilos.erro} role="alert">{erro.mensagem}</p>}
      <div className={estilos.acoes}>
        <Botao principal type="submit" disabled={enviando}>{enviando ? "Salvando…" : "Avançar"}</Botao>
        {anterior >= 0 && <Botao onClick={voltar} disabled={enviando}>Voltar</Botao>}
        {pergunta.pulavel && revisao === null && (
          <Botao onClick={() => salvar(null)} disabled={enviando}>Ainda não sei</Botao>
        )}
      </div>
    </form>
  );
}

export function Entrevista() {
  const { estado, tentarDeNovo } = useConsulta<Plano>("/plano");

  return (
    <>
      <h1>Entrevista</h1>
      {estado.situacao === "carregando" && <p role="status">Carregando…</p>}
      {estado.situacao === "erro" && (
        <AvisoDeErro mensagem={estado.mensagem} aoTentarDeNovo={tentarDeNovo} />
      )}
      {estado.situacao === "pronto" && <Perguntas planoInicial={estado.dados} aoRecarregar={tentarDeNovo} />}
    </>
  );
}
