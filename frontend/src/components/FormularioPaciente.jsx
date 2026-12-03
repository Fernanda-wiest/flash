import { useEffect, useState } from "react";
import { listarTumores, analisar } from "../api.js";

const NOMES_TUMOR = { cabeca_pescoco: "Cabeça e pescoço", pulmao: "Pulmão", bexiga: "Bexiga" };
const ORGAOS = {
  parotida: "Parótida (saliva)",
  pulmao: "Pulmão",
  medula: "Medula espinhal",
  coracao: "Coração",
};

export default function FormularioPaciente({ exame, onVoltar, onResultado }) {
  const [tumores, setTumores] = useState([]);
  const [paciente, setPaciente] = useState({
    idade: 60, peso_kg: 70, altura_cm: 170, sexo: "F",
    tipo_tumor: "cabeca_pescoco", orgao_vizinho: "parotida",
    quimio_junto: false, radioterapia_previa: false,
  });
  const [tratamento, setTratamento] = useState({ n_conv: 35, n_flash: 5, fmf: 1.25, fracao_orgao: 0.5 });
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

  function mudarTratamento(campo, valor) {
    setTratamento({ ...tratamento, [campo]: Number(valor) });
  }

  async function calcular(evento) {
    evento.preventDefault();
    setCalculando(true);
    setErro("");
    try {
      const { origem: _origem, ...geometria } = exame;
      onResultado(await analisar({ paciente, ...geometria, ...tratamento }));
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
      </div>

      <div className="linha">
        <label>
          Tipo de tumor
          <select value={paciente.tipo_tumor} onChange={(e) => mudar("tipo_tumor", e.target.value)}>
            {tumores.map((t) => <option key={t} value={t}>{NOMES_TUMOR[t] ?? t}</option>)}
          </select>
        </label>
        <label>
          Órgão vizinho a proteger
          <select value={paciente.orgao_vizinho} onChange={(e) => mudar("orgao_vizinho", e.target.value)}>
            {Object.entries(ORGAOS).map(([valor, nome]) => <option key={valor} value={valor}>{nome}</option>)}
          </select>
        </label>
      </div>

      <div className="linha marcar">
        <label><input type="checkbox" checked={paciente.quimio_junto} onChange={(e) => mudar("quimio_junto", e.target.checked)} /> Faz quimioterapia junto</label>
        <label><input type="checkbox" checked={paciente.radioterapia_previa} onChange={(e) => mudar("radioterapia_previa", e.target.checked)} /> Já fez radioterapia</label>
      </div>

      <h3>Tratamentos</h3>
      <div className="linha">
        <label>Sessões convencionais (2 Gy)<input type="number" value={tratamento.n_conv} onChange={(e) => mudarTratamento("n_conv", e.target.value)} /></label>
        <label>Sessões FLASH<input type="number" value={tratamento.n_flash} onChange={(e) => mudarTratamento("n_flash", e.target.value)} /></label>
        <label>Fator FLASH (FMF)<input type="number" step="0.05" value={tratamento.fmf} onChange={(e) => mudarTratamento("fmf", e.target.value)} /></label>
        <label>Fração da dose no órgão<input type="number" step="0.05" min="0" max="1" value={tratamento.fracao_orgao} onChange={(e) => mudarTratamento("fracao_orgao", e.target.value)} /></label>
      </div>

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
