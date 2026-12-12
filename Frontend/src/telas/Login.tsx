import { useEffect, useRef, useState, type FormEvent } from "react";

import { ErroDaApi } from "../api/cliente";
import type { Credenciais } from "../api/useSessao";
import { AvisoDeErro } from "../componentes/Aviso";
import { Botao } from "../componentes/Botao";
import { Campo } from "../componentes/Campo";
import estilos from "./Login.module.css";

type Props = {
  aoEntrar: (credenciais: Credenciais) => Promise<void>;
  aviso?: string;
  aoVerificarNovamente?: () => void;
};

export function Login({ aoEntrar, aviso, aoVerificarNovamente }: Props) {
  const titulo = useRef<HTMLHeadingElement>(null);
  const campoSenha = useRef<HTMLInputElement>(null);
  const [usuario, setUsuario] = useState("");
  const [senha, setSenha] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState("");

  useEffect(() => { titulo.current?.focus(); }, []);
  useEffect(() => {
    if (erro) campoSenha.current?.focus();
  }, [erro]);

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    if (enviando) return;

    setErro("");
    setEnviando(true);
    try {
      await aoEntrar({ usuario: usuario.trim(), senha });
    } catch (falha) {
      setSenha("");
      if (falha instanceof ErroDaApi && falha.status === 401) {
        setErro("Usuário ou senha inválidos.");
      } else {
        setErro(falha instanceof ErroDaApi ? falha.message : "Não foi possível entrar. Tente novamente.");
      }
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section className={estilos.cartao} aria-labelledby="titulo-login">
      <h1 id="titulo-login" ref={titulo} tabIndex={-1}>Entrar</h1>
      {aviso && <p role="status">{aviso}</p>}
      {aoVerificarNovamente && !enviando && (
        <AvisoDeErro
          mensagem="Não foi possível verificar sua sessão."
          aoTentarDeNovo={aoVerificarNovamente}
        />
      )}
      <form className={estilos.formulario} onSubmit={enviar}>
        <Campo
          rotulo="Usuário"
          name="usuario"
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
          value={usuario}
          onChange={(evento) => setUsuario(evento.target.value)}
          required
          disabled={enviando}
        />
        <Campo
          rotulo="Senha"
          ref={campoSenha}
          name="senha"
          type="password"
          autoComplete="current-password"
          value={senha}
          onChange={(evento) => setSenha(evento.target.value)}
          required
          disabled={enviando}
        />
        {erro && <p className={estilos.erro} role="alert">{erro}</p>}
        <Botao principal type="submit" disabled={enviando}>
          {enviando ? "Entrando…" : "Entrar"}
        </Botao>
      </form>
    </section>
  );
}
