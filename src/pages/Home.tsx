
import { BarChart3, Target, ArrowRight } from 'lucide-react'

type HomeProps = {
  onCorrigir: () => void
  onComparar: () => void
}

function Home({ onCorrigir, onComparar }: HomeProps) {
  return (
    <main className="home">
      <header className="header">
        <div className="brand">
          <div className="brand-icon">C</div>
          <span>Converta <strong>AI</strong></span>
        </div>

        <span className="header-label">INTELIGÊNCIA DE MARKETING</span>
      </header>

      <section className="hero">
        <span className="eyebrow">INTELIGÊNCIA PARA SUAS CAMPANHAS</span>

        <h1>
          Decisões melhores começam com
          <span> dados inteligentes.</span>
        </h1>

        <p>
          Analise o comportamento dos seus clientes, identifique
          riscos de não conversão e descubra como investir melhor.
        </p>
      </section>

      <section className="options">
        <article className="option-card">
          <div className="card-icon">
            <Target size={25} />
          </div>

          <h2>Corrigir campanha</h2>

          <p>
            Identifique clientes com risco de não conversão e descubra
            quais comportamentos merecem atenção.
          </p>

          <button type="button" onClick={onCorrigir}>
            Analisar campanha
            <ArrowRight size={18} />
          </button>
        </article>

        <article className="option-card">
          <div className="card-icon">
            <BarChart3 size={25} />
          </div>

          <h2>Comparar campanhas</h2>

          <p>
            Compare campanhas já testadas, avalie os riscos e tenha
            mais informações para decidir onde investir.
          </p>

          <button type="button" onClick={onComparar}>
            Comparar campanhas
            <ArrowRight size={18} />
          </button>
        </article>
      </section>

      <footer className="footer">
        <span>CONVERTA AI © 2026</span>
        <span>Erre pequeno. Descubra cedo. Invista certo.</span>
      </footer>
    </main>
  )
}

export default Home
