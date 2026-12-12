import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import { Campo } from "./Campo";

afterEach(cleanup);

test("liga o rótulo, a ajuda e o erro ao campo", () => {
  render(<Campo rotulo="Missão" ajuda="Diga quem ela ajuda." erro="Escreva uma resposta." />);

  const entrada = screen.getByLabelText("Missão");
  const descricao = (entrada.getAttribute("aria-describedby") ?? "")
    .split(" ")
    .map((id) => document.getElementById(id)?.textContent);

  expect(entrada.getAttribute("aria-invalid")).toBe("true");
  expect(descricao).toEqual(["Diga quem ela ajuda.", "Escreva uma resposta."]);
});
