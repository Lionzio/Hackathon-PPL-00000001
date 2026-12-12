import { useState } from "react";

import estilos from "./App.module.css";
import { Acesso } from "./telas/Acesso";
import { Assistente } from "./telas/Assistente";
import { Entrevista } from "./telas/Entrevista";
import { Matriz } from "./telas/Matriz";
import { Painel } from "./telas/Painel";
import { Semana } from "./telas/Semana";

const TELAS = [
  { nome: "Entrevista", Tela: Entrevista },
  { nome: "Matriz", Tela: Matriz },
  { nome: "Semana", Tela: Semana },
  { nome: "Painel", Tela: Painel },
  { nome: "Assistente", Tela: Assistente },
  { nome: "Acesso", Tela: Acesso },
];

export function App() {
  const [atual, setAtual] = useState(TELAS[0]);

  return (
    <>
      <header className={estilos.topo}>
        <div className={estilos.conteudo}>
          <p className={estilos.marca}>Planejamento da ONG</p>
          <nav className={estilos.navegacao} aria-label="Principal">
            {TELAS.map((tela) => (
              <button
                key={tela.nome}
                type="button"
                className={estilos.aba}
                aria-current={tela === atual ? "page" : undefined}
                onClick={() => setAtual(tela)}
              >
                {tela.nome}
              </button>
            ))}
          </nav>
        </div>
      </header>
      <main className={estilos.principal}>
        <atual.Tela />
      </main>
    </>
  );
}
