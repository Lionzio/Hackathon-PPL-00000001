/** As datas da API são dias (`AAAA-MM-DD`). As contas usam UTC para o fuso não mudar o dia. */

const DIA = 24 * 60 * 60 * 1000;

function emUtc(data: string): Date {
  const [ano, mes, dia] = data.split("-").map(Number);
  return new Date(Date.UTC(ano, mes - 1, dia));
}

export function formatarData(data: string): string {
  return data.split("-").reverse().join("/");
}

export function somarDias(data: string, dias: number): string {
  return new Date(emUtc(data).getTime() + dias * DIA).toISOString().slice(0, 10);
}

/** Segunda-feira igual ou anterior à data. */
export function segundaDaSemana(data: string): string {
  return somarDias(data, -((emUtc(data).getUTCDay() + 6) % 7));
}

/** O dia de hoje no relógio da pessoa. */
export function hoje(): string {
  const agora = new Date();
  const doisDigitos = (numero: number) => String(numero).padStart(2, "0");
  return `${agora.getFullYear()}-${doisDigitos(agora.getMonth() + 1)}-${doisDigitos(agora.getDate())}`;
}
