import { useEffect, useState } from "react";

import type { components } from "../api/tipos.gerado";
import { useConsulta } from "../api/useConsulta";
import { Aviso, AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import estilos from "./Painel.module.css";
import { PainelFormulario, type Tipo } from "./PainelFormulario";

type Dados = components["schemas"]["PainelMatriz"];
type Sessao = components["schemas"]["SessaoResposta"];
type Objetivo = Dados["objetivos"][number];
type Meta = Objetivo["metas"][number];
type Registro = Dados["registros"][number];
type Filtro = "todos" | Tipo;

const FILTROS: { valor: Filtro; nome: string; vazio: string }[] = [
  {
    valor: "todos",
    nome: "Todos",
    vazio: "Nada registrado ainda. As atas de reunião e os relatórios de atendimento aparecerão aqui.",
  },
  { valor: "ata", nome: "Atas", vazio: "Nenhuma ata registrada ainda." },
  { valor: "atendimento", nome: "Atendimentos", vazio: "Nenhum atendimento registrado ainda." },
];

const LACUNAS: Record<string, string> = { medida: "medida", prazo: "prazo", responsavel: "responsável" };

/** `AAAA-MM-DD` para `DD/MM/AAAA`, sem `Date`, que poderia mudar o dia pelo fuso. */
const formatarData = (data: string) => data.split("-").reverse().join("/");

export function Painel() {
  const sessao = useConsulta<Sessao>("/sessao");
  const painel = useConsulta<Dados>("/painel");
  const [anterior, setAnterior] = useState<Dados | null>(null);
  const [filtro, setFiltro] = useState<Filtro>("todos");

  // Guarda a última leitura, para a tela não sumir enquanto se atualiza.
  useEffect(() => {
    if (painel.estado.situacao === "pronto") setAnterior(painel.estado.dados);
    if (painel.estado.situacao === "erro") setAnterior(null);
  }, [painel.estado]);

  const permissoes = sessao.estado.situacao === "pronto" ? sessao.estado.dados.permissoes : null;
  const carregando = painel.estado.situacao === "carregando";
  const dados = painel.estado.situacao === "pronto" ? painel.estado.dados : carregando ? anterior : null;

  const consultas = [painel, sessao];
  const mensagemDeErro = consultas.map(({ estado }) => (estado.situacao === "erro" ? estado.mensagem : "")).find(Boolean);

  /** Refaz tudo o que falhou, com um só clique. */
  function tentarDeNovo() {
    consultas.filter(({ estado }) => estado.situacao === "erro").forEach((consulta) => consulta.tentarDeNovo());
  }

  function aoSalvar(tipo: Tipo) {
    // O registro novo não pode ficar escondido pelo filtro.
    setFiltro((atual) => (atual === tipo ? atual : "todos"));
    painel.tentarDeNovo();
  }

  return (
    <>
      <h1>Painel</h1>
      {(carregando || sessao.estado.situacao === "carregando") && (
        <p role="status">{dados ? "Carregando os dados atualizados…" : "Carregando…"}</p>
      )}
      {mensagemDeErro && (
        <div className={estilos.espaco}>
          <AvisoDeErro mensagem={mensagemDeErro} aoTentarDeNovo={tentarDeNovo} />
        </div>
      )}
      {dados && (
        <>
          <p className={estilos.total}>
            <strong>{dados.total_atendimentos.toLocaleString("pt-BR")}</strong>{" "}
            {dados.total_atendimentos === 1 ? "atendimento no total" : "atendimentos no total"}
          </p>
          <section aria-labelledby="painel-objetivos">
            <h2 id="painel-objetivos">Objetivos e metas</h2>
            {dados.objetivos.length === 0 ? (
              <Aviso>
                <p>Nenhum objetivo ainda. Depois da entrevista, os objetivos, as metas e o avanço aparecerão aqui.</p>
              </Aviso>
            ) : (
              dados.objetivos.map((objetivo) => <CartaoDoObjetivo key={objetivo.id} objetivo={objetivo} />)
            )}
          </section>
        </>
      )}
      {permissoes?.includes("registros:criar") && <PainelFormulario aoSalvar={aoSalvar} />}
      {dados && permissoes && (
        <section aria-labelledby="painel-registros">
          <h2 id="painel-registros">Atas e atendimentos</h2>
          {permissoes.includes("registros:ler") ? (
            <Registros registros={dados.registros} filtro={filtro} aoFiltrar={setFiltro} />
          ) : (
            <Aviso>
              <p>
                Seu papel vê só os totais. O conteúdo das atas e dos relatórios de atendimento fica com a Gestão e a
                Administração.
              </p>
            </Aviso>
          )}
        </section>
      )}
    </>
  );
}

function CartaoDoObjetivo({ objetivo }: { objetivo: Objetivo }) {
  const { concluidas, total } = objetivo.avanco;
  const avanco =
    total === 0
      ? "sem plano de ação"
      : `${concluidas} de ${total} ${total === 1 ? "tarefa concluída" : "tarefas concluídas"}`;

  return (
    <article className={estilos.cartao}>
      <h3>{objetivo.titulo}</h3>
      <p>
        Avanço: <strong>{avanco}</strong>
      </p>
      {objetivo.metas.length === 0 ? (
        <p>Nenhuma meta neste objetivo ainda.</p>
      ) : (
        <ul className={estilos.lista} aria-label={`Metas de ${objetivo.titulo}`}>
          {objetivo.metas.map((meta) => (
            <ItemDaMeta key={meta.id} meta={meta} />
          ))}
        </ul>
      )}
    </article>
  );
}

function ItemDaMeta({ meta }: { meta: Meta }) {
  const lacunas = meta.lacunas.map((lacuna) => LACUNAS[lacuna] ?? lacuna).join(", ");
  return (
    <li className={estilos.item}>
      <p className={estilos.descricao}>{meta.descricao}</p>
      <dl className={estilos.detalhes}>
        <div>
          <dt>Situação</dt>
          <dd>
            {meta.situacao === "completa" ? "Completa" : "Incompleta"}
            {lacunas && `. Falta: ${lacunas}`}
          </dd>
        </div>
        <div>
          <dt>Prazo</dt>
          <dd>{meta.prazo ? formatarData(meta.prazo) : "Não informado"}</dd>
        </div>
        <div>
          <dt>Medida</dt>
          <dd>{meta.medida ?? "Não informada"}</dd>
        </div>
        {meta.resultado && (
          <div>
            <dt>Resultado alcançado</dt>
            <dd>{meta.resultado}</dd>
          </div>
        )}
      </dl>
    </li>
  );
}

function Registros({
  registros,
  filtro,
  aoFiltrar,
}: {
  registros: Registro[];
  filtro: Filtro;
  aoFiltrar: (filtro: Filtro) => void;
}) {
  // A ordem, do mais recente ao mais antigo, já vem da API (RN20).
  const visiveis = registros.filter((registro) => filtro === "todos" || registro.tipo === filtro);
  return (
    <>
      <div className={estilos.filtros} role="group" aria-label="Filtrar registros">
        {FILTROS.map(({ valor, nome }) => (
          <Botao
            key={valor}
            principal={valor === filtro}
            aria-pressed={valor === filtro}
            onClick={() => aoFiltrar(valor)}
          >
            {nome}
          </Botao>
        ))}
      </div>
      {visiveis.length === 0 ? (
        <Aviso>
          <p>{FILTROS.find(({ valor }) => valor === filtro)?.vazio}</p>
        </Aviso>
      ) : (
        <ul className={estilos.lista} aria-label="Registros">
          {visiveis.map((registro) => (
            <li key={registro.id} className={estilos.cartao}>
              <p className={estilos.descricao}>
                {registro.tipo === "ata" ? "Ata" : "Atendimento"} · {formatarData(registro.data)}
              </p>
              {registro.tipo === "ata" ? (
                <p className={estilos.texto}>{registro.texto}</p>
              ) : (
                <p className={estilos.texto}>
                  {registro.atividade}: {registro.total.toLocaleString("pt-BR")}{" "}
                  {registro.total === 1 ? "atendimento" : "atendimentos"}
                </p>
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
