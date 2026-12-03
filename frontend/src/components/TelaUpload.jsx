import { useState } from "react";
import { enviarTomografia, contornoPorLimiar } from "../api.js";

export default function TelaUpload({ onPronto }) {
  const [modo, setModo] = useState("tomografia");
  const [arquivos, setArquivos] = useState([]);
  const [huMin, setHuMin] = useState(20);
  const [huMax, setHuMax] = useState(80);
  const [diametros, setDiametros] = useState([4, 4, 3.6]);
  const [profundidade, setProfundidade] = useState(5);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState("");

  async function usarTomografia() {
    setCarregando(true);
    setErro("");
    try {
      const envio = await enviarTomografia(arquivos);
      const contorno = await contornoPorLimiar(envio.id, huMin, huMax);
      onPronto({
        fatias: contorno.fatias,
        profundidade_cm: contorno.profundidade_cm,
        origem: `da tomografia (${envio.n_fatias} fatias)`,
      });
    } catch (e) {
      setErro(e.message);
    } finally {
      setCarregando(false);
    }
  }

  function usarLaudo() {
    onPronto({
      diametros_cm: diametros.map(Number),
      profundidade_cm: Number(profundidade),
      origem: "do laudo (3 diâmetros)",
    });
  }

  function mudarDiametro(i, valor) {
    const novos = [...diametros];
    novos[i] = valor;
    setDiametros(novos);
  }

  return (
    <section className="cartao">
      <h2>1. O tumor</h2>
      <div className="abas">
        <button className={modo === "tomografia" ? "ativa" : ""} onClick={() => setModo("tomografia")}>
          Tenho a tomografia
        </button>
        <button className={modo === "laudo" ? "ativa" : ""} onClick={() => setModo("laudo")}>
          Só tenho o laudo
        </button>
      </div>

      {modo === "tomografia" ? (
        <>
          <label>
            Arquivos DICOM (.dcm) de todas as fatias
            <input type="file" multiple accept=".dcm" onChange={(e) => setArquivos([...e.target.files])} />
          </label>
          <div className="linha">
            <label>HU mínimo<input type="number" value={huMin} onChange={(e) => setHuMin(Number(e.target.value))} /></label>
            <label>HU máximo<input type="number" value={huMax} onChange={(e) => setHuMax(Number(e.target.value))} /></label>
          </div>
          <p className="dica">O tumor é marcado em cada fatia pelos pixels com valor (HU) dentro dessa faixa.</p>
          <button className="principal" disabled={!arquivos.length || carregando} onClick={usarTomografia}>
            {carregando ? "Calculando..." : `Usar ${arquivos.length} arquivos`}
          </button>
        </>
      ) : (
        <>
          <div className="linha">
            {["Comprimento", "Largura", "Altura"].map((nome, i) => (
              <label key={nome}>
                {nome} (cm)
                <input type="number" step="0.1" value={diametros[i]} onChange={(e) => mudarDiametro(i, e.target.value)} />
              </label>
            ))}
          </div>
          <label>
            Profundidade do tumor (cm)
            <input type="number" step="0.1" value={profundidade} onChange={(e) => setProfundidade(e.target.value)} />
          </label>
          <button className="principal" onClick={usarLaudo}>Continuar</button>
        </>
      )}

      {erro && <p className="erro">{erro}</p>}
    </section>
  );
}
