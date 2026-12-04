const ORGAOS = {
  parotida: { nome: "a parótida (glândula da saliva)", complicacao: "boca seca" },
  pulmao: { nome: "o pulmão", complicacao: "inflamação do pulmão (pneumonite)" },
  reto: { nome: "o reto", complicacao: "sangramento do reto" },
  medula: { nome: "a medula espinhal", complicacao: "lesão da medula" },
  coracao: { nome: "o coração", complicacao: "inflamação do coração (pericardite)" },
};

const num = (x, casas = 1) => x.toLocaleString("pt-BR", { maximumFractionDigits: casas });
const pct = (x) => `${num(x * 100)}%`;

export default function Explicacao({ resultado }) {
  const { convencional: conv, flash, protocolo, parametros } = resultado;
  const orgao = ORGAOS[protocolo.orgao_vizinho] ?? { nome: protocolo.orgao_vizinho, complicacao: "complicação" };
  const extra = resultado.dose_extra_convencional;
  const apoia = flash.tcp >= conv.tcp && flash.ntcp <= conv.ntcp;

  return (
    <div className="cartao explicacao">
      <h2>O que estes resultados mostram</h2>
      <p>
        <strong>A hipótese do trabalho:</strong> na radioterapia convencional, o tumor volta a crescer
        entre as sessões, e por isso ela precisa de mais dose para dar o mesmo resultado. O FLASH termina
        em poucos dias, e o tumor não tem tempo de crescer.
      </p>
      <ol>
        <li>
          <strong>O tratamento que o app escolheu.</strong> Convencional: {conv.sessoes} sessões de{" "}
          {num(conv.dose_por_sessao)} Gy ({num(conv.dose_total)} Gy em {conv.duracao_dias} dias). FLASH:{" "}
          {flash.sessoes} sessões de {num(flash.dose_por_sessao)} Gy ({num(flash.dose_total)} Gy em{" "}
          {flash.duracao_dias} dias), com o mesmo efeito no tumor. Órgão protegido: {orgao.nome}.{" "}
          <small>({protocolo.fonte})</small>
        </li>
        <li>
          <strong>O tumor crescendo no meio do tratamento.</strong> A partir do dia {num(parametros.tk_dias, 0)}{" "}
          o tumor acelera e repõe as células que morreram.{" "}
          {conv.dose_perdida > 0 ? (
            <>
              A convencional dura {conv.duracao_dias} dias, então perde {num(conv.dose_perdida)} Gy. Para
              compensar, seriam precisos mais {Number.isFinite(extra) ? `${num(extra)} Gy` : "doses sem fim"}{" "}
              (a série geométrica, porque a dose extra também alonga o tratamento).
            </>
          ) : (
            <>A convencional termina antes disso, então quase não perde dose.</>
          )}{" "}
          O FLASH termina no dia {flash.duracao_dias} e não perde nada.
        </li>
        <li>
          <strong>Controle do tumor.</strong> Sem o crescimento, a convencional controlaria o tumor em{" "}
          {pct(conv.tcp_planejado)} dos casos. Com o crescimento, cai para {pct(conv.tcp)}. O FLASH fica em{" "}
          {pct(flash.tcp)}.
        </li>
        <li>
          <strong>Tecido sadio.</strong> A chance de {orgao.complicacao} vai de {pct(conv.ntcp)} na
          convencional para {pct(flash.ntcp)} no FLASH, usando o fator FLASH de {num(protocolo.fmf, 2)}.
          {resultado.fmf_minimo <= 1
            ? " Mesmo sem o efeito FLASH (fator 1), ele não machucaria mais que a convencional, porque a dose total é menor."
            : ` Para o FLASH não machucar mais que a convencional, basta um fator de ${num(resultado.fmf_minimo, 2)}.`}
        </li>
      </ol>
      <p className={apoia ? "conclusao sim" : "conclusao"}>
        {apoia
          ? "Neste paciente, os números apoiam a hipótese: o FLASH controla o tumor pelo menos tão bem quanto a convencional, com menos dose total e menos dano ao órgão vizinho."
          : "Neste paciente, a vantagem do FLASH não aparece em tudo. Compare as linhas da tabela para ver onde ela some."}
      </p>
      <p className="dica">
        O fator FLASH vem de estudos em animais: em humanos ele ainda não foi medido. Por isso tudo aqui é
        estimativa dos alunos a partir dos estudos disponíveis.
      </p>
    </div>
  );
}
