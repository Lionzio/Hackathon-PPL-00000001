import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import { App } from "./App";

afterEach(cleanup);

test("indica a tela atual e troca de tela pela navegação", () => {
  render(<App />);

  fireEvent.click(screen.getByRole("button", { name: "Matriz" }));

  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Matriz");
  expect(screen.getByRole("button", { name: "Matriz" }).getAttribute("aria-current")).toBe("page");
  expect(screen.getByRole("button", { name: "Entrevista" }).getAttribute("aria-current")).toBeNull();
});
