import type { components } from "../api/tipos.gerado";
import { useConsulta } from "../api/useConsulta";
import { AvisoDeErro } from "../componentes/Aviso";
import estilos from "./Semana.module.css";

type Modelo = components["schemas"]["ModeloResposta"];

export function Semana() {
  const { estado, tentarDeNovo } = useConsulta<Modelo[]>("/modelos");

  return (
    <>
      <h1>Semana</h1>
      <p>Em construção. Por enquanto, a tela mostra os modelos de plano de ação.</p>
      <h2>Modelos de plano de ação</h2>
      {estado.situacao === "carregando" && <p role="status">Carregando…</p>}
      {estado.situacao === "erro" && (
        <AvisoDeErro mensagem={estado.mensagem} aoTentarDeNovo={tentarDeNovo} />
      )}
      {estado.situacao === "pronto" && (
        <ul className={estilos.modelos}>
          {estado.dados.map((modelo) => (
            <li key={modelo.id} className={estilos.modelo}>
              <h3>{modelo.nome}</h3>
              <ol>
                {modelo.etapas.map((etapa) => (
                  <li key={etapa.titulo}>{etapa.titulo}</li>
                ))}
              </ol>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
