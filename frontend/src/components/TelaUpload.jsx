import { useState } from "react";
import { enviarTomografia, marcarTumor } from "../api.js";

export default function TelaUpload({ onPronto }) {
  const [modo, setModo] = useState("tomografia");
  const [arquivos, setArquivos] = useState([]);
  const [diametros, setDiametros] = useState([4, 4, 3.6]);
  const [profundidade, setProfundidade] = useState(5);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState("");

  async function usarTomografia() {
    setCarregando(true);
    setErro("");
    try {
      const envio = await enviarTomografia(arquivos);
      const contorno = await marcarTumor(envio.id);
      onPronto({
        fatias: contorno.fatias,
        profundidade_cm: contorno.profundidade_cm,
        origem: `da tomografia (${envio.n_fatias} fatias). O app achou o tumor sozinho, entre ${Math.round(contorno.hu_min)} e ${Math.round(contorno.hu_max)} HU`,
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
          <p className="dica">
            O app calcula o tumor através da análise das imagens e com fórmulas matemáticas: ele procura a região mais clara que os músculos e mais escura que o osso
            (tumor realçado pelo contraste) e fica com o maior pedaço contínuo.
          </p>
          <button className="principal" disabled={!arquivos.length || carregando} onClick={usarTomografia}>
            {carregando ? "Procurando o tumor..." : `Usar ${arquivos.length} arquivos`}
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
