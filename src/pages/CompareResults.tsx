
import {
  ArrowLeft,
  Users,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  Lightbulb,
  Target,
} from 'lucide-react'

type CompareResultsProps = {
  onBack: () => void
}

function CompareResults({ onBack }: CompareResultsProps) {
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

        {/* VISÃO GERAL DAS CAMPANHAS */}
        <section className="results-section">
          <h2>Visão geral</h2>

          <div className="comparison-grid">
            <article className="comparison-card">
              <span className="campaign-label">CAMPANHA A</span>

              <h3>Primeira campanha</h3>

              <div className="comparison-main-metric">
                <Users size={21} />
                <strong>250</strong>
                <span>Clientes analisados</span>
              </div>

              <div className="comparison-risk">
                <AlertTriangle size={19} />
                <div>
                  <strong>42 clientes em risco</strong>
                  <span>16,8% de risco de não conversão</span>
                </div>
              </div>

              <div className="comparison-safe">
                <CheckCircle2 size={19} />
                <div>
                  <strong>208 clientes sem alerta</strong>
                  <span>83,2% dos clientes analisados</span>
                </div>
              </div>
            </article>

            <article className="comparison-card">
              <span className="campaign-label">CAMPANHA B</span>

              <h3>Segunda campanha</h3>

              <div className="comparison-main-metric">
                <Users size={21} />
                <strong>300</strong>
                <span>Clientes analisados</span>
              </div>

              <div className="comparison-risk">
                <AlertTriangle size={19} />
                <div>
                  <strong>30 clientes em risco</strong>
                  <span>10% de risco de não conversão</span>
                </div>
              </div>

              <div className="comparison-safe">
                <CheckCircle2 size={19} />
                <div>
                  <strong>270 clientes sem alerta</strong>
                  <span>90% dos clientes analisados</span>
                </div>
              </div>
            </article>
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
            <div className="risk-comparison-item">
              <div className="risk-comparison-heading">
                <strong>Campanha A</strong>
                <strong>16,8%</strong>
              </div>

              <div className="comparison-progress">
                <div
                  className="comparison-progress-fill campaign-a-fill"
                  style={{ width: '16.8%' }}
                />
              </div>
            </div>

            <div className="risk-comparison-item">
              <div className="risk-comparison-heading">
                <strong>Campanha B</strong>
                <strong>10%</strong>
              </div>

              <div className="comparison-progress">
                <div
                  className="comparison-progress-fill campaign-b-fill"
                  style={{ width: '10%' }}
                />
              </div>
            </div>

            <div className="comparison-difference">
              <TrendingUp size={20} />

              <div>
                <strong>Diferença de 6,8 pontos percentuais</strong>
                <span>
                  A Campanha B apresenta menor percentual de risco.
                </span>
              </div>
            </div>
          </div>
        </section>

        {/* RESULTADO DA COMPARAÇÃO */}
        <section className="results-section">
          <div className="comparison-conclusion">
            <div className="conclusion-icon">
              <Target size={25} />
            </div>

            <span className="eyebrow">RESULTADO DA COMPARAÇÃO</span>

            <h2>
              Campanha B apresenta indicadores mais favoráveis
            </h2>

            <p>
              A Campanha B apresenta menor percentual de clientes
              com risco de não conversão em comparação à Campanha A.
              A diferença indica um cenário mais favorável nos
              indicadores analisados.
            </p>
          </div>
        </section>

        {/* OPORTUNIDADES DE MELHORIA */}
        <section className="results-section">
          <div className="action-heading">
            <div>
              <span className="eyebrow">PRÓXIMOS PASSOS</span>

              <h2>Oportunidades de melhoria</h2>

              <p className="section-description">
                Observe os pontos de atenção e as oportunidades
                identificadas em cada campanha.
              </p>
            </div>
          </div>

          <div className="comparison-grid">
            <article className="action-card">
              <div className="action-icon">
                <AlertTriangle size={22} />
              </div>

              <span className="action-priority high">
                MAIOR ATENÇÃO
              </span>

              <h3>Campanha A</h3>

              <p>
                Investigue os sinais associados ao maior percentual
                de risco e avalie estratégias de reengajamento
                para os clientes sinalizados.
              </p>

              <div className="action-focus">
                <strong>Foco da análise:</strong>
                <span>Comportamentos associados ao risco</span>
              </div>
            </article>

            <article className="action-card">
              <div className="action-icon">
                <Lightbulb size={22} />
              </div>

              <span className="action-priority medium">
                OPORTUNIDADE
              </span>

              <h3>Campanha B</h3>

              <p>
                Investigue quais padrões estão associados aos
                indicadores mais favoráveis e avalie se essas
                estratégias podem ser aplicadas em outros contextos.
              </p>

              <div className="action-focus">
                <strong>Foco da análise:</strong>
                <span>Padrões associados ao menor risco</span>
              </div>
            </article>
          </div>
        </section>

        {/* AVISO */}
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