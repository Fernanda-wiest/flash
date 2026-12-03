const BASE = "http://localhost:8000";

async function pedir(caminho, opcoes = {}) {
  const resposta = await fetch(BASE + caminho, opcoes);
  const dados = await resposta.json();
  if (!resposta.ok) {
    throw new Error(typeof dados.detail === "string" ? dados.detail : "Dados inválidos");
  }
  return dados;
}

export function listarTumores() {
  return pedir("/tumores");
}

export function enviarTomografia(arquivos) {
  const formulario = new FormData();
  for (const arquivo of arquivos) formulario.append("arquivos", arquivo);
  return pedir("/tomografia", { method: "POST", body: formulario });
}

export function contornoPorLimiar(id, huMin, huMax) {
  return pedir(`/tomografia/${id}/limiar`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ hu_min: huMin, hu_max: huMax }),
  });
}

export function analisar(pedido) {
  return pedir("/analise", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(pedido),
  });
}
