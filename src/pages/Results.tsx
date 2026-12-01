import {
  ArrowLeft,
  Users,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
} from 'lucide-react'

type ResultsProps = {
  onBack: () => void
}

function Results({ onBack }: ResultsProps) {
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
          Confira os sinais de risco identificados e os indicadores
          de comportamento da sua campanha.
        </p>

        {/* VISÃO GERAL */}
        <div className="metrics-grid">
          <article className="metric-card">
            <Users size={22} />
            <span>Clientes analisados</span>
            <strong>250</strong>
          </article>

          <article className="metric-card risk-metric">
            <AlertTriangle size={22} />
            <span>Em risco de não conversão</span>
            <strong>42</strong>
          </article>

          <article className="metric-card success-metric">
            <CheckCircle2 size={22} />
            <span>Sem alerta de risco</span>
            <strong>208</strong>
          </article>

          <article className="metric-card">
            <TrendingUp size={22} />
            <span>Percentual em risco</span>
            <strong>16,8%</strong>
          </article>
        </div>

        {/* ONDE ALOCAR ESFORÇOS */}
        <section className="results-section">
          <div className="action-heading">
            <div>
              <span className="eyebrow">PRÓXIMOS PASSOS</span>

              <h2>Oportunidades de melhoria</h2>

              <p className="section-description">
                Pontos de atenção e oportunidades identificados
                para orientar suas próximas ações.
              </p>
            </div>
          </div>

          <div className="action-grid">
            <article className="action-card">
              <div className="action-icon">
                <Users size={22} />
              </div>

              <span className="action-priority high">
                PRIORIDADE ALTA
              </span>

              <h3>Reengajamento de clientes</h3>

              <p>
                Concentre a investigação nos clientes sinalizados.
                Avalie ações de reengajamento para
                aqueles com baixo envolvimento.
              </p>

              <div className="action-focus">
                <strong>Onde concentrar:</strong>
                <span>Clientes com alertas de risco</span>
              </div>
            </article>

            <article className="action-card">
              <div className="action-icon">
                <TrendingUp size={22} />
              </div>

              <span className="action-priority medium">
                PRIORIDADE MÉDIA
              </span>

              <h3>Comunicação e engajamento</h3>

              <p>
                Investigue taxas de abertura, cliques e interação
                com os canais de comunicação. Teste novas mensagens
                e chamadas para ação.
              </p>

              <div className="action-focus">
                <strong>Onde concentrar:</strong>
                <span>E-mails e interações digitais</span>
              </div>
            </article>

            <article className="action-card">
              <div className="action-icon">
                <AlertTriangle size={22} />
              </div>

              <span className="action-priority strategic">
                ANÁLISE ESTRATÉGICA
              </span>

              <h3>Avaliação de padrões</h3>

              <p>
                Observe os comportamentos e indicadores associados
                aos alertas de risco. Identifique pontos que podem
                ser melhorados na estratégia da campanha.
              </p>

              <div className="action-focus">
                <strong>Onde concentrar:</strong>
                <span>Sinais e padrões identificados</span>
              </div>
            </article>
          </div>
        </section>

        {/* AVISO SOBRE OS RESULTADOS */}
        <p className="results-disclaimer">
          Um alerta representa uma estimativa de risco,
          não uma certeza de que o cliente deixará de converter.
        </p>
      </section>
    </main>
  )
}

export default Results