import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer,
} from "recharts";

const COR_CONV = "#f47230";
const COR_FLASH = "#257de0";
const porcento = (x) => `${Math.round(x * 100)}%`;
const umaCasa = (x) => x.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
const legenda = (nome) => <span style={{ color: "#191919" }}>{nome}</span>;

function GraficoLinhas({ titulo, dados, eixoX, unidadeX, conv, flash, formato }) {
  return (
    <figure className="cartao">
      <figcaption>{titulo}</figcaption>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={dados} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid stroke="#e5e5e5" vertical={false} />
          <XAxis dataKey={eixoX} unit={unidadeX} tick={{ fontSize: 12 }} />
          <YAxis tickFormatter={formato} tick={{ fontSize: 12 }} width={48} />
          <Tooltip formatter={formato} labelFormatter={(x) => `${x}${unidadeX}`} />
          <Legend formatter={legenda} />
          <Line dataKey={conv} name="Convencional" stroke={COR_CONV} strokeWidth={2} strokeDasharray="6 4" dot={false} />
          <Line dataKey={flash} name="FLASH" stroke={COR_FLASH} strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </figure>
  );
}

function juntarCelulas(conv, flash) {
  return conv.map((ponto) => ({
    dia: ponto.dia,
    conv: ponto.log10_celulas,
    flash: flash.find((f) => f.dia === ponto.dia)?.log10_celulas,
  }));
}

export default function GraficosComparativos({ graficos, convencional, flash }) {
  const barras = [
    { nome: "Controle do tumor", conv: convencional.tcp, flash: flash.tcp },
    { nome: "Complicação no órgão", conv: convencional.ntcp, flash: flash.ntcp },
    { nome: "Sangue irradiado", conv: convencional.sangue_irradiado, flash: flash.sangue_irradiado },
  ];

  return (
    <div className="graficos">
      <GraficoLinhas
        titulo="Chance de controlar o tumor conforme a dose"
        dados={graficos.tcp_ntcp} eixoX="dose" unidadeX=" Gy"
        conv="tcp_conv" flash="tcp_flash" formato={porcento}
      />
      <GraficoLinhas
        titulo="Chance de complicação no órgão conforme a dose"
        dados={graficos.tcp_ntcp} eixoX="dose" unidadeX=" Gy"
        conv="ntcp_conv" flash="ntcp_flash" formato={porcento}
      />
      <GraficoLinhas
        titulo="Células do tumor vivas (log₁₀) a cada dia"
        dados={juntarCelulas(graficos.celulas_conv, graficos.celulas_flash)}
        eixoX="dia" unidadeX=" d" conv="conv" flash="flash" formato={umaCasa}
      />
      <figure className="cartao">
        <figcaption>Resumo lado a lado</figcaption>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={barras} barGap={2} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
            <CartesianGrid stroke="#e5e5e5" vertical={false} />
            <XAxis dataKey="nome" tick={{ fontSize: 12 }} />
            <YAxis tickFormatter={porcento} domain={[0, 1]} tick={{ fontSize: 12 }} width={48} />
            <Tooltip formatter={porcento} />
            <Legend formatter={legenda} />
            <Bar dataKey="conv" name="Convencional" fill={COR_CONV} radius={[4, 4, 0, 0]} />
            <Bar dataKey="flash" name="FLASH" fill={COR_FLASH} radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </figure>
    </div>
  );
}
