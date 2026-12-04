import { useEffect, useState } from "react";
import { listarTumores, analisar } from "../api.js";

const NOMES_TUMOR = { cabeca_pescoco: "Cabeça e pescoço", pulmao: "Pulmão", bexiga: "Bexiga" };

export default function FormularioPaciente({ exame, onVoltar, onResultado }) {
  const [tumores, setTumores] = useState([]);
  const [paciente, setPaciente] = useState({
    idade: 60, peso_kg: 70, altura_cm: 170, sexo: "F", tipo_tumor: "cabeca_pescoco",
  });
  const [calculando, setCalculando] = useState(false);
  const [erro, setErro] = useState("");

  useEffect(() => {
    listarTumores()
      .then(setTumores)
      .catch(() => setErro("A API não respondeu. Ela está ligada (uvicorn)?"));
  }, []);

  function mudar(campo, valor) {
    setPaciente({ ...paciente, [campo]: valor });
  }

  async function calcular(evento) {
    evento.preventDefault();
    setCalculando(true);
    setErro("");
    try {
      const { origem: _origem, ...geometria } = exame;
      onResultado(await analisar({ paciente, ...geometria }));
    } catch (e) {
      setErro(e.message);
    } finally {
      setCalculando(false);
    }
  }

  return (
    <form className="cartao" onSubmit={calcular}>
      <h2>2. O paciente</h2>
      <p className="dica">Tumor medido a partir {exame.origem}.</p>

      <div className="linha">
        <label>Idade<input type="number" value={paciente.idade} onChange={(e) => mudar("idade", Number(e.target.value))} /></label>
        <label>Peso (kg)<input type="number" value={paciente.peso_kg} onChange={(e) => mudar("peso_kg", Number(e.target.value))} /></label>
        <label>Altura (cm)<input type="number" value={paciente.altura_cm} onChange={(e) => mudar("altura_cm", Number(e.target.value))} /></label>
        <label>
          Sexo
          <select value={paciente.sexo} onChange={(e) => mudar("sexo", e.target.value)}>
            <option value="F">Feminino</option>
            <option value="M">Masculino</option>
          </select>
        </label>
        <label>
          Tipo de tumor
          <select value={paciente.tipo_tumor} onChange={(e) => mudar("tipo_tumor", e.target.value)}>
            {tumores.map((t) => <option key={t} value={t}>{NOMES_TUMOR[t] ?? t}</option>)}
          </select>
        </label>
      </div>

      <p className="dica">
        O resto o app escolhe sozinho pelo tipo de tumor: o órgão vizinho a proteger, o número de sessões
        de cada tratamento e a dose do FLASH. O peso, a altura e o sexo dão o volume de sangue do paciente.
      </p>

      {erro && <p className="erro">{erro}</p>}
      <div className="botoes">
        <button type="button" onClick={onVoltar}>Voltar</button>
        <button type="submit" className="principal" disabled={calculando}>
          {calculando ? "Calculando..." : "Calcular"}
        </button>
      </div>
    </form>
  );
}
