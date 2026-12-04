import GraficosComparativos from "./GraficosComparativos.jsx";
import Explicacao from "./Explicacao.jsx";

const numero = (x) => x.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const pct = (x) => `${numero(x * 100)}%`;
const gy = (x) => `${numero(x)} Gy`;

const LINHAS = [
  ["Sessões", (e) => e.sessoes],
  ["Dose por sessão", (e) => gy(e.dose_por_sessao)],
  ["Dose total", (e) => gy(e.dose_total)],
  ["Duração", (e) => `${e.duracao_dias} dias`],
  ["Dose perdida pelo crescimento do tumor", (e) => gy(e.dose_perdida)],
  ["Chance de controlar o tumor (TCP)", (e) => pct(e.tcp)],
  ["Chance de complicação no órgão (NTCP)", (e) => pct(e.ntcp)],
  ["Sangue irradiado", (e) => pct(e.sangue_irradiado)],
];

export default function PainelResultados({ resultado, onRecomecar }) {
  const { geometria, convencional, flash } = resultado;
  const extra = resultado.dose_extra_convencional;

  return (
    <section className="resultados">
      <div className="destaques">
        <div className="destaque"><span>Volume do tumor</span><strong>{numero(geometria.volume_cm3)} cm³</strong></div>
        <div className="destaque"><span>Dose perdida na convencional</span><strong>{gy(convencional.dose_perdida)}</strong></div>
        <div className="destaque"><span>Dose extra para compensar</span><strong>{Number.isFinite(extra) ? gy(extra) : "nenhuma basta"}</strong></div>
        <div className="destaque"><span>Fator FLASH mínimo para empatar</span><strong>{resultado.fmf_minimo.toLocaleString("pt-BR", { maximumFractionDigits: 2 })}</strong></div>
      </div>

      <Explicacao resultado={resultado} />

      <div className="cartao">
        <h2>3. Comparação</h2>
        <table>
          <thead>
            <tr><th></th><th className="conv">Convencional</th><th className="flash">FLASH</th></tr>
          </thead>
          <tbody>
            {LINHAS.map(([nome, valor]) => (
              <tr key={nome}><td>{nome}</td><td>{valor(convencional)}</td><td>{valor(flash)}</td></tr>
            ))}
          </tbody>
        </table>
      </div>

      <GraficosComparativos graficos={resultado.graficos} convencional={convencional} flash={flash} />

      <div className="cartao">
        <h2>Efeitos colaterais esperados</h2>
        <ul className="efeitos">
          {resultado.efeitos_colaterais.map((e) => (
            <li key={e.esquema + e.efeito}>
              <span className={`etiqueta ${e.esquema}`}>{e.esquema === "flash" ? "FLASH" : "Convencional"}</span>
              {e.efeito}
              <small> ({e.tipo}; visto em {e.origem_do_dado}; {e.fonte})</small>
            </li>
          ))}
        </ul>
      </div>

      <p className="aviso">{resultado.aviso}</p>
      <button onClick={onRecomecar}>Novo paciente</button>
    </section>
  );
}
