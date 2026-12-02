import { Navigate, useLocation } from 'react-router-dom'
import {
  ArrowLeft,
  Users,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  Lightbulb,
  Target,
} from 'lucide-react'
import type { Analise, Comparacao } from '../services/api'
import { formatarNumero, formatarPct } from '../services/api'

type CompareResultsProps = {
  onBack: () => void
}

function CardVisaoGeral({ letra, titulo, analise }: {
  letra: 'A' | 'B'
  titulo: string
  analise: Analise
}) {
  const r = analise.resumo
  const pctSemAlerta = Math.round((100 - r.pct_risco) * 10) / 10

  return (
    <article className="comparison-card">
      <span className="campaign-label">CAMPANHA {letra}</span>
      <h3>{titulo}</h3>
      <span>{analise.arquivo}</span>

      <div className="comparison-main-metric">
        <Users size={21} />
        <strong>{formatarNumero(r.clientes_analisados)}</strong>
        <span>Clientes analisados</span>
      </div>

      <div className="comparison-risk">
        <AlertTriangle size={19} />
        <div>
          <strong>{formatarNumero(r.em_risco)} clientes em risco</strong>
          <span>{formatarPct(r.pct_risco)} de risco de não conversão</span>
        </div>
      </div>

      <div className="comparison-safe">
        <CheckCircle2 size={19} />
        <div>
          <strong>{formatarNumero(r.fora_de_risco)} clientes sem alerta</strong>
          <span>{formatarPct(pctSemAlerta)} dos clientes analisados</span>
        </div>
      </div>
    </article>
  )
}

function CardMelhoria({ letra, analise, melhor }: {
  letra: 'A' | 'B'
  analise: Analise
  melhor: 'A' | 'B' | null
}) {
  const sinal = analise.principais_sinais[0]
  const ehMelhor = melhor === letra
  const empate = melhor === null

  const rotulo = ehMelhor ? 'OPORTUNIDADE' : empate ? 'ATENÇÃO' : 'MAIOR ATENÇÃO'
  const classe = ehMelhor || empate ? 'medium' : 'high'
  const Icone = ehMelhor ? Lightbulb : AlertTriangle

  return (
    <article className="action-card">
      <div className="action-icon">
        <Icone size={22} />
      </div>

      <span className={`action-priority ${classe}`}>{rotulo}</span>

      <h3>Campanha {letra}</h3>

      <p>
        {sinal
          ? `${sinal.nome}: ${formatarPct(Math.abs(sinal.diferenca_pct))} abaixo de quem compra. ${sinal.dica}`
          : analise.recomendacoes[0]}
      </p>

      <div className="action-focus">
        <strong>Foco da análise:</strong>
        <span>{sinal ? sinal.nome : 'Manter a estratégia atual'}</span>
      </div>
    </article>
  )
}

function CompareResults({ onBack }: CompareResultsProps) {
  const location = useLocation()
  const resultado = location.state as Comparacao | null

  if (!resultado) return <Navigate to="/comparar" replace />

  const { campanha_a: a, campanha_b: b, melhor, diferenca_pp, mensagem } = resultado

  return (
    <main className="home results-page">
      <header className="header">
        <div className="brand">
          <span>Converta <strong>AI</strong></span>
        </div>

        <button className="back-button" onClick={onBack}>
          <ArrowLeft size={18} />
          Voltar
        </button>
      </header>

      <section className="results-content">
        <span className="eyebrow">RELATÓRIO DE ANÁLISE COMPARATIVA</span>

        <h1>Comparação de campanhas</h1>

        <p>
          Confira as diferenças entre as campanhas analisadas
          e identifique qual apresenta indicadores de risco
          mais favoráveis.
        </p>

        {/* VISÃO GERAL */}
        <section className="results-section">
          <h2>Visão geral</h2>

          <div className="comparison-grid">
            <CardVisaoGeral letra="A" titulo="Primeira campanha" analise={a} />
            <CardVisaoGeral letra="B" titulo="Segunda campanha" analise={b} />
          </div>
        </section>

        {/* COMPARAÇÃO DOS INDICADORES */}
        <section className="results-section">
          <div className="action-heading">
            <div>
              <span className="eyebrow">ANÁLISE DE RISCO</span>
              <h2>Comparação dos indicadores</h2>
              <p className="section-description">
                Compare o percentual de clientes com risco
                de não conversão em cada campanha.
              </p>
            </div>
          </div>

          <div className="risk-comparison">
            {[{ letra: 'A', analise: a }, { letra: 'B', analise: b }].map(({ letra, analise }) => (
              <div className="risk-comparison-item" key={letra}>
                <div className="risk-comparison-heading">
                  <strong>Campanha {letra}</strong>
                  <strong>{formatarPct(analise.resumo.pct_risco)}</strong>
                </div>

                <div className="comparison-progress">
                  <div
                    className={`comparison-progress-fill campaign-${letra.toLowerCase()}-fill`}
                    style={{ width: `${analise.resumo.pct_risco}%` }}
                  />
                </div>
              </div>
            ))}

            <div className="comparison-difference">
              <TrendingUp size={20} />

              <div>
                <strong>
                  Diferença de {formatarNumero(diferenca_pp)} pontos percentuais
                </strong>
                <span>
                  {melhor
                    ? `A Campanha ${melhor} apresenta menor percentual de risco.`
                    : 'Diferença pequena: empate técnico.'}
                </span>
              </div>
            </div>
          </div>
        </section>

        {/* RESULTADO */}
        <section className="results-section">
          <div className="comparison-conclusion">
            <div className="conclusion-icon">
              <Target size={25} />
            </div>

            <span className="eyebrow">RESULTADO DA COMPARAÇÃO</span>

            <h2>
              {melhor
                ? `Campanha ${melhor} apresenta indicadores mais favoráveis`
                : 'As campanhas têm risco parecido'}
            </h2>

            <p>{mensagem}</p>
          </div>
        </section>

        {/* OPORTUNIDADES DE MELHORIA */}
        <section className="results-section">
          <div className="action-heading">
            <div>
              <span className="eyebrow">PRÓXIMOS PASSOS</span>

              <h2>Oportunidades de melhoria</h2>

              <p className="section-description">
                Principal comportamento a corrigir em cada campanha.
              </p>
            </div>
          </div>

          <div className="comparison-grid">
            <CardMelhoria letra="A" analise={a} melhor={melhor} />
            <CardMelhoria letra="B" analise={b} melhor={melhor} />
          </div>
        </section>

        <p className="results-disclaimer">
          Os alertas representam estimativas de risco, não certezas
          de que os clientes deixarão de converter. Menor risco
          previsto não garante maior conversão efetiva.
        </p>
      </section>
    </main>
  )
}

export default CompareResults
