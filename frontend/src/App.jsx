import { useState } from "react";
import TelaUpload from "./components/TelaUpload.jsx";
import FormularioPaciente from "./components/FormularioPaciente.jsx";
import PainelResultados from "./components/PainelResultados.jsx";

const ETAPAS = ["Tumor", "Paciente", "Resultados"];

export default function App() {
  const [etapa, setEtapa] = useState(0);
  const [exame, setExame] = useState(null);
  const [resultado, setResultado] = useState(null);

  function recomecar() {
    setExame(null);
    setResultado(null);
    setEtapa(0);
  }

  return (
    <div className="app">
      <header>
        <h1>FLASH <span>vs</span> convencional</h1>
        <p>Mede o tumor, calcula a dose e compara o controle do tumor e o dano ao tecido sadio.</p>
        <ol className="etapas">
          {ETAPAS.map((nome, i) => (
            <li key={nome} className={i === etapa ? "atual" : i < etapa ? "feita" : ""}>
              {i + 1}. {nome}
            </li>
          ))}
        </ol>
      </header>

      <main>
        {etapa === 0 && (
          <TelaUpload onPronto={(dados) => { setExame(dados); setEtapa(1); }} />
        )}
        {etapa === 1 && (
          <FormularioPaciente
            exame={exame}
            onVoltar={() => setEtapa(0)}
            onResultado={(dados) => { setResultado(dados); setEtapa(2); }}
          />
        )}
        {etapa === 2 && <PainelResultados resultado={resultado} onRecomecar={recomecar} />}
      </main>

      <footer>Protótipo acadêmico de Cálculo 2. Não serve para decisão clínica.</footer>
    </div>
  );
}
