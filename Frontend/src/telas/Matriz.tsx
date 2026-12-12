import { useState } from "react";

import { pedir } from "../api/cliente";
import type { components } from "../api/tipos.gerado";
import { useConsulta } from "../api/useConsulta";
import { Aviso, AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import estilos from "./Matriz.module.css";
import { MatrizFormulario, type CampoDaMatriz } from "./MatrizFormulario";

type Plano = components["schemas"]["PlanoMatriz"];
type Objetivo = components["schemas"]["ObjetivoMatriz"];
type Meta = components["schemas"]["MetaMatriz"];
type Sessao = components["schemas"]["SessaoResposta"];

const LACUNAS: Record<string, string> = {
  medida: "Falta a medida",
  prazo: "Falta o prazo",
  responsavel: "Falta o responsável",
};

const SITUACOES: Record<string, string> = { completa: "Completa", incompleta: "Incompleta" };

const CAMPOS_DA_META: CampoDaMatriz[] = [
  { nome: "descricao", rotulo: "Descrição da meta", ajuda: "Exemplo: realizar uma feira artesanal." },
  { nome: "medida", rotulo: "Medida", ajuda: "Como vocês vão saber que deu certo? Exemplo: número de expositores." },
  { nome: "prazo", rotulo: "Prazo", tipo: "date" },
  { nome: "responsavel", rotulo: "Responsável", ajuda: "Informe a função, não o nome da pessoa." },
  {
    nome: "resultado",
    rotulo: "Resultado alcançado (opcional)",
    ajuda: "Exemplo: 12 expositores. Não escreva nomes nem informações de saúde de crianças ou famílias.",
  },
];

/** A data vem como AAAA-MM-DD. Sem `Date`, o fuso não desloca o dia. */
function formatarData(data: string) {
  return data.split("-").reverse().join("/");
}

/** Na API, campo vazio é nulo: só a descrição é obrigatória, e quem confere é a API. */
function corpoDaMeta({ descricao, ...opcionais }: Record<string, string>) {
  return {
    descricao,
    ...Object.fromEntries(Object.entries(opcionais).map(([nome, valor]) => [nome, valor.trim() || null])),
  };
}

/** Botão que dá lugar a um formulário e recebe o foco de volta quando ele fecha. */
function Edicao({
  rotulo,
  titulo = rotulo,
  campos,
  iniciais,
  aoSalvar,
}: {
  rotulo: string;
  titulo?: string;
  campos: CampoDaMatriz[];
  iniciais?: Record<string, string | null>;
  aoSalvar: (valores: Record<string, string>) => Promise<void>;
}) {
  const [aberto, setAberto] = useState(false);
  const [jaAbriu, setJaAbriu] = useState(false);

  if (!aberto) {
    return (
      <Botao
        aria-label={titulo}
        autoFocus={jaAbriu}
        onClick={() => {
          setAberto(true);
          setJaAbriu(true);
        }}
      >
        {rotulo}
      </Botao>
    );
  }
  return (
    <MatrizFormulario
      titulo={titulo}
      campos={campos}
      iniciais={iniciais}
      aoCancelar={() => setAberto(false)}
      aoSalvar={async (valores) => {
        await aoSalvar(valores);
        setAberto(false);
      }}
    />
  );
}

function CartaoDaMeta({ meta, podeEditar, aoMudar }: { meta: Meta; podeEditar: boolean; aoMudar: (meta: Meta) => void }) {
  const rotulo = meta.lacunas.length > 0 ? "Completar meta" : "Editar meta";
  return (
    <li className={estilos.meta}>
      <h4>{meta.descricao}</h4>
      <dl className={estilos.dados}>
        <div>
          <dt>Situação</dt>
          <dd>{SITUACOES[meta.situacao] ?? meta.situacao}</dd>
        </div>
        <div>
          <dt>Prazo</dt>
          <dd>{meta.prazo ? formatarData(meta.prazo) : "Não informado"}</dd>
        </div>
        <div>
          <dt>Responsável</dt>
          <dd>{meta.responsavel || "Não informado"}</dd>
        </div>
        <div>
          <dt>Medida</dt>
          <dd>{meta.medida || "Não informada"}</dd>
        </div>
        <div>
          <dt>Resultado alcançado</dt>
          <dd>{meta.resultado || "Não informado"}</dd>
        </div>
      </dl>
      {meta.lacunas.length > 0 && (
        <ul className={estilos.lacunas} aria-label="O que falta nesta meta">
          {meta.lacunas.map((lacuna) => (
            <li key={lacuna}>{LACUNAS[lacuna] ?? `Falta: ${lacuna}`}</li>
          ))}
        </ul>
      )}
      {podeEditar && (
        <Edicao
          rotulo={rotulo}
          titulo={`${rotulo}: ${meta.descricao}`}
          campos={CAMPOS_DA_META}
          iniciais={{
            descricao: meta.descricao,
            medida: meta.medida,
            prazo: meta.prazo,
            responsavel: meta.responsavel,
            resultado: meta.resultado,
          }}
          aoSalvar={async (valores) =>
            aoMudar(await pedir<Meta>(`/metas/${meta.id}`, { metodo: "PUT", corpo: corpoDaMeta(valores) }))
          }
        />
      )}
    </li>
  );
}

function Conteudo({ inicial, podeEditar }: { inicial: Plano; podeEditar: boolean }) {
  const [plano, setPlano] = useState(inicial);

  function mudarMetas(objetivoId: number, mudar: (metas: Meta[]) => Meta[]) {
    setPlano((atual) => ({
      ...atual,
      objetivos: atual.objetivos.map((objetivo) =>
        objetivo.id === objetivoId ? { ...objetivo, metas: mudar(objetivo.metas) } : objetivo,
      ),
    }));
  }

  // O contrato muda a missão e a visão respondendo de novo à pergunta da entrevista (RN3).
  async function salvarTexto(pergunta: "missao" | "visao", resposta: string) {
    const { missao, visao } = await pedir<Plano>(`/entrevista/${pergunta}`, { metodo: "PUT", corpo: { resposta } });
    setPlano((atual) => ({ ...atual, missao, visao }));
  }

  if (!plano.missao && !plano.visao && plano.objetivos.length === 0) {
    return (
      <Aviso>
        <p>O plano ainda está vazio.</p>
        <p>
          {podeEditar
            ? "Comece pela Entrevista, no menu acima: são sete perguntas, uma por vez. As respostas aparecem aqui."
            : "Quando a entrevista for respondida, a missão, a visão, os objetivos e as metas aparecem aqui."}
        </p>
      </Aviso>
    );
  }

  const textos = [
    { pergunta: "missao", nome: "Missão", valor: plano.missao, falta: "Falta a missão" },
    { pergunta: "visao", nome: "Visão", valor: plano.visao, falta: "Falta a visão" },
  ] as const;

  return (
    <>
      <div className={estilos.textos}>
        {textos.map(({ pergunta, nome, valor, falta }) => (
          <section key={pergunta} className={estilos.cartao}>
            <h2>{nome}</h2>
            {valor ? <p className={estilos.texto}>{valor}</p> : <p className={estilos.falta}>{falta}</p>}
            {podeEditar && (
              <Edicao
                rotulo={`${valor ? "Editar" : "Informar"} ${nome.toLowerCase()}`}
                campos={[{ nome: "resposta", rotulo: nome }]}
                iniciais={{ resposta: valor }}
                aoSalvar={({ resposta }) => salvarTexto(pergunta, resposta)}
              />
            )}
          </section>
        ))}
      </div>

      <h2>Objetivos e metas</h2>
      {plano.objetivos.length === 0 && <p className={estilos.falta}>Falta o primeiro objetivo</p>}
      {plano.objetivos.map((objetivo) => (
        <section key={objetivo.id} className={estilos.cartao}>
          <h3>{objetivo.titulo}</h3>
          {objetivo.metas.length === 0 && <p className={estilos.falta}>Falta uma meta para este objetivo</p>}
          {objetivo.metas.length > 0 && (
            <ul className={estilos.metas}>
              {objetivo.metas.map((meta) => (
                <CartaoDaMeta
                  key={meta.id}
                  meta={meta}
                  podeEditar={podeEditar}
                  aoMudar={(nova) =>
                    mudarMetas(objetivo.id, (metas) => metas.map((outra) => (outra.id === nova.id ? nova : outra)))
                  }
                />
              ))}
            </ul>
          )}
          {podeEditar && (
            <Edicao
              rotulo="Incluir meta"
              titulo={`Incluir meta: ${objetivo.titulo}`}
              campos={CAMPOS_DA_META}
              aoSalvar={async (valores) => {
                const nova = await pedir<Meta>(`/objetivos/${objetivo.id}/metas`, {
                  metodo: "POST",
                  corpo: corpoDaMeta(valores),
                });
                mudarMetas(objetivo.id, (metas) => [...metas, nova]);
              }}
            />
          )}
        </section>
      ))}

      {podeEditar && (
        <Edicao
          rotulo="Incluir objetivo"
          campos={[
            { nome: "titulo", rotulo: "Título do objetivo", ajuda: "Qual é o resultado que vocês querem alcançar?" },
          ]}
          aoSalvar={async (valores) => {
            const novo = await pedir<Objetivo>("/objetivos", { metodo: "POST", corpo: valores });
            setPlano((atual) => ({ ...atual, objetivos: [...atual.objetivos, novo] }));
          }}
        />
      )}
    </>
  );
}

export function Matriz() {
  const plano = useConsulta<Plano>("/plano");
  const sessao = useConsulta<Sessao>("/sessao");
  const podeEditar = sessao.estado.situacao === "pronto" && sessao.estado.dados.permissoes.includes("plano:editar");

  function tentarDeNovo() {
    plano.tentarDeNovo();
    if (sessao.estado.situacao === "erro") sessao.tentarDeNovo();
  }

  return (
    <>
      <h1>Matriz</h1>
      {plano.estado.situacao === "carregando" && <p role="status">Carregando…</p>}
      {plano.estado.situacao === "erro" && (
        <AvisoDeErro mensagem={plano.estado.mensagem} aoTentarDeNovo={tentarDeNovo} />
      )}
      {plano.estado.situacao === "pronto" && (
        <>
          {sessao.estado.situacao === "erro" && (
            <AvisoDeErro
              mensagem="Não foi possível conferir a sua permissão para editar."
              aoTentarDeNovo={sessao.tentarDeNovo}
            />
          )}
          <Conteudo inicial={plano.estado.dados} podeEditar={podeEditar} />
        </>
      )}
    </>
  );
}
