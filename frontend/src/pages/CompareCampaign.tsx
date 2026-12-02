import { useState } from 'react'
import type { ChangeEvent } from 'react'
import {
  ArrowLeft,
  Upload,
  FileSpreadsheet,
  X,
  GitCompareArrows,
  Download,
} from 'lucide-react'
import { enviarParaComparacao } from '../services/api'
import type { Comparacao } from '../services/api'


type CompareCampaignProps = {
  onBack: () => void
  onAnalyze: (resultado: Comparacao) => void
}

function CompareCampaign({ onBack, onAnalyze }: CompareCampaignProps) {
  const [arquivoA, setArquivoA] = useState<File | null>(null)
  const [arquivoB, setArquivoB] = useState<File | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)

  async function compararCampanhas() {
    if (!arquivoA || !arquivoB) return

    setErro('')
    setCarregando(true)

    try {
      const resultado = await enviarParaComparacao(arquivoA, arquivoB)
      onAnalyze(resultado)
    } catch (e) {
      setErro(e instanceof Error ? e.message : 'Erro inesperado ao comparar as campanhas.')
      setCarregando(false)
    }
  }

  function selecionarArquivo(
    event: ChangeEvent<HTMLInputElement>,
    campanha: 'A' | 'B',
  ) {
    const file = event.target.files?.[0]

    if (!file) return

    const extensaoValida = /\.(csv|xlsx)$/i.test(file.name)

    if (!extensaoValida) {
      setErro('Formato inválido. Envie um arquivo CSV ou Excel.')
      event.target.value = ''
      return
    }

    setErro('')

    if (campanha === 'A') {
      setArquivoA(file)
    } else {
      setArquivoB(file)
    }

    event.target.value = ''
  }

  function removerArquivo(campanha: 'A' | 'B') {
    if (campanha === 'A') {
      setArquivoA(null)
    } else {
      setArquivoB(null)
    }

    setErro('')
  }

  // Tela exibida enquanto as campanhas estão sendo comparadas
  if (carregando) {
    return (
      <main className="home loading-page">
        <div className="loading-card">
          <div className="loading-spinner"></div>

          <h2>Comparando suas campanhas...</h2>

          <p>
            Estamos analisando os dados das duas campanhas
            e preparando os resultados.
          </p>
        </div>
      </main>
    )
  }

  return (
    <main className="home">
      <header className="header">
        <div className="brand">
          <span>Converta <strong>AI</strong></span>
        </div>

        <button className="back-button" onClick={onBack}>
          <ArrowLeft size={18} />
          Voltar
        </button>
      </header>

      <section className="upload-content compare-content">
        <span className="eyebrow">ANÁLISE COMPARATIVA</span>

        <h1>Comparar campanhas</h1>

        <p>
          Envie duas planilhas de campanhas já testadas para comparar
          os resultados e identificar diferenças no desempenho.
        </p>

        <div className="template-links">

          <a
    href="/modelo-converta-ai-instrucoes.xlsx"
    download
    className="template-download"
  >
    <FileSpreadsheet size={18} />
    Baixar modelo com instruções de preenchimento
  </a>

  <a
    href="/modelo-converta-ai.xlsx"
    download
    className="template-download"
  >
    <Download size={18} />
    Baixar modelo de planilha
  </a>
</div>

        <div className="compare-grid">
          <div className="upload-card compare-card">
            <div className="upload-icon">
              <FileSpreadsheet size={27} />
            </div>

            <span className="campaign-label">CAMPANHA A</span>
            <h2>Primeira campanha</h2>

            <label className="upload-area">
              <input
                type="file"
                accept=".csv,.xlsx"
                hidden
                onChange={(event) => selecionarArquivo(event, 'A')}
              />

              <Upload size={27} />
              <strong>Selecionar planilha</strong>
              <span>CSV ou XLSX</span>
            </label>

            {arquivoA && (
              <div className="selected-file">
                <FileSpreadsheet size={22} />

                <div>
                  <strong>{arquivoA.name}</strong>
                  <span>{(arquivoA.size / 1024).toFixed(1)} KB</span>
                </div>

                <button
                  type="button"
                  onClick={() => removerArquivo('A')}
                  aria-label="Remover arquivo da campanha A"
                >
                  <X size={18} />
                </button>
              </div>
            )}
          </div>

          <div className="compare-symbol">
            <GitCompareArrows size={25} />
          </div>

          <div className="upload-card compare-card">
            <div className="upload-icon">
              <FileSpreadsheet size={27} />
            </div>

            <span className="campaign-label">CAMPANHA B</span>
            <h2>Segunda campanha</h2>

            <label className="upload-area">
              <input
                type="file"
                accept=".csv,.xlsx"
                hidden
                onChange={(event) => selecionarArquivo(event, 'B')}
              />

              <Upload size={27} />
              <strong>Selecionar planilha</strong>
              <span>CSV ou XLSX</span>
            </label>

            {arquivoB && (
              <div className="selected-file">
                <FileSpreadsheet size={22} />

                <div>
                  <strong>{arquivoB.name}</strong>
                  <span>{(arquivoB.size / 1024).toFixed(1)} KB</span>
                </div>

                <button
                  type="button"
                  onClick={() => removerArquivo('B')}
                  aria-label="Remover arquivo da campanha B"
                >
                  <X size={18} />
                </button>
              </div>
            )}
          </div>
        </div>

        {erro && <p className="error-message">{erro}</p>}

        <button
          className="analyze-button compare-button"
          type="button"
          disabled={!arquivoA || !arquivoB || carregando}
          onClick={compararCampanhas}
        >
          <GitCompareArrows size={18} />
          Comparar campanhas
        </button>

        <span className="upload-note">
          As duas planilhas devem seguir o mesmo padrão de dados.
        </span>
      </section>
    </main>
  )
}

export default CompareCampaign

