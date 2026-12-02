import { Navigate, useLocation } from 'react-router-dom'
import {
  ArrowLeft,
  Users,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
} from 'lucide-react'
import type { Analise } from '../services/api'
import { formatarDinheiro, formatarNumero, formatarPct } from '../services/api'

type ResultsProps = {
  onBack: () => void
}

const ICONES = [Users, TrendingUp, AlertTriangle]
const PRIORIDADES = [
  { classe: 'high', rotulo: 'PRIORIDADE ALTA' },
  { classe: 'medium', rotulo: 'PRIORIDADE MÉDIA' },
  { classe: 'strategic', rotulo: 'ANÁLISE ESTRATÉGICA' },
]

function Results({ onBack }: ResultsProps) {
  const location = useLocation()
  const resultado = location.state as Analise | null

  // Se a página for aberta sem análise (ex.: apertou F5), volta para o envio
  if (!resultado) return <Navigate to="/corrigir" replace />

  const { resumo, principais_sinais, recomendacoes } = resultado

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
        <span className="eyebrow">RELATÓRIO DE DESEMPENHO</span>

        <h1>Resultado da análise</h1>

        <p>
          Planilha <strong>{resultado.arquivo}</strong>: nível de risco{' '}
          <strong>{resumo.nivel}</strong>. Investimento em clientes sinalizados:{' '}
          <strong>{formatarDinheiro(resumo.investimento_em_risco)}</strong>.
        </p>

        {/* VISÃO GERAL */}
        <div className="metrics-grid">
          <article className="metric-card">
            <Users size={22} />
            <span>Clientes analisados</span>
            <strong>{formatarNumero(resumo.clientes_analisados)}</strong>
          </article>

          <article className="metric-card risk-metric">
            <AlertTriangle size={22} />
            <span>Em risco de não conversão</span>
            <strong>{formatarNumero(resumo.em_risco)}</strong>
          </article>

          <article className="metric-card success-metric">
            <CheckCircle2 size={22} />
            <span>Sem alerta de risco</span>
            <strong>{formatarNumero(resumo.fora_de_risco)}</strong>
          </article>

          <article className="metric-card">
            <TrendingUp size={22} />
            <span>Percentual em risco</span>
            <strong>{formatarPct(resumo.pct_risco)}</strong>
          </article>
        </div>

        {/* OPORTUNIDADES DE MELHORIA */}
        <section className="results-section">
          <div className="action-heading">
            <div>
              <span className="eyebrow">PRÓXIMOS PASSOS</span>

              <h2>Oportunidades de melhoria</h2>

              <p className="section-description">
                Comportamentos dos clientes em risco que ficaram mais abaixo
                da média de quem compra.
              </p>
            </div>
          </div>

          <div className="action-grid">
            {principais_sinais.length > 0 ? (
              principais_sinais.map((sinal, i) => {
                const Icone = ICONES[i % ICONES.length]
                const prioridade = PRIORIDADES[i % PRIORIDADES.length]

                return (
                  <article className="action-card" key={sinal.variavel}>
                    <div className="action-icon">
                      <Icone size={22} />
                    </div>

                    <span className={`action-priority ${prioridade.classe}`}>
                      {prioridade.rotulo}
                    </span>

                    <h3>{sinal.nome}</h3>

                    <p>
                      {formatarPct(Math.abs(sinal.diferenca_pct))} abaixo de quem compra
                      (média {formatarNumero(sinal.media_clientes_em_risco)} contra{' '}
                      {formatarNumero(sinal.media_quem_compra)}). {sinal.dica}
                    </p>

                    <div className="action-focus">
                      <strong>Onde concentrar:</strong>
                      <span>{sinal.nome}</span>
                    </div>
                  </article>
                )
              })
            ) : (
              <article className="action-card">
                <div className="action-icon">
                  <CheckCircle2 size={22} />
                </div>

                <span className="action-priority strategic">ANÁLISE ESTRATÉGICA</span>

                <h3>Comportamento dentro do esperado</h3>

                <p>{recomendacoes[0]}</p>

                <div className="action-focus">
                  <strong>Onde concentrar:</strong>
                  <span>Manter a estratégia atual</span>
                </div>
              </article>
            )}
          </div>
        </section>

        <p className="results-disclaimer">
          Um alerta representa uma estimativa de risco,
          não uma certeza de que o cliente deixará de converter.
        </p>
      </section>
    </main>
  )
}

export default Results
