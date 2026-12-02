import { useState } from 'react'
import type { ChangeEvent } from 'react'
import { ArrowLeft, Upload, FileSpreadsheet, X, Download } from 'lucide-react'

type CorrectCampaignProps = {
  onBack: () => void
  onAnalyze: () => void
}

function CorrectCampaign({ onBack, onAnalyze }: CorrectCampaignProps) {
  const [arquivo, setArquivo] = useState<File | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)

  function analisarCampanha() {
    if (!arquivo) return

    setCarregando(true)

    // Simula o tempo de processamento da análise
    setTimeout(() => {
      onAnalyze()
    }, 2000)
  }

  function selecionarArquivo(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]

    if (!file) return

    const extensaoValida = /\.(csv|xlsx|xls)$/i.test(file.name)

    if (!extensaoValida) {
      setErro('Formato inválido. Envie um arquivo CSV ou Excel.')
      setArquivo(null)
      event.target.value = ''
      return
    }

    setErro('')
    setArquivo(file)
    event.target.value = ''
  }

  function removerArquivo() {
    setArquivo(null)
    setErro('')
  }

  // Tela exibida enquanto a análise está sendo processada
  if (carregando) {
    return (
      <main className="home loading-page">
        <div className="loading-card">
          <div className="loading-spinner"></div>

          <h2>Analisando sua campanha...</h2>

          <p>
            Estamos processando os dados e preparando os resultados.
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

      <section className="upload-content">
        <span className="eyebrow">ANÁLISE DE CAMPANHA</span>

        <h1>Corrigir campanha</h1>

        <p>
          Envie os dados da sua campanha para identificar clientes
          com risco de não conversão e descobrir pontos que merecem atenção.
        </p>

        <div className="upload-card">
          <div className="upload-icon">
            <Upload size={28} />
          </div>

          <h2>Envie sua planilha</h2>

          <p>
            Selecione o arquivo com os dados dos clientes da campanha.
          </p>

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

          <label className="upload-area">
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={selecionarArquivo}
              hidden
            />

            <FileSpreadsheet size={30} />

            <strong>Clique para selecionar um arquivo</strong>
            <span>Formatos aceitos: CSV, XLSX e XLS</span>
          </label>

          {erro && <p className="error-message">{erro}</p>}

          {arquivo && (
            <div className="selected-file">
              <FileSpreadsheet size={22} />

              <div>
                <strong>{arquivo.name}</strong>
                <span>{(arquivo.size / 1024).toFixed(1)} KB</span>
              </div>

              <button
                type="button"
                onClick={removerArquivo}
                aria-label="Remover arquivo"
              >
                <X size={18} />
              </button>
            </div>
          )}

          <button
            className="analyze-button"
            type="button"
            disabled={!arquivo || carregando}
            onClick={analisarCampanha}
          >
            Analisar campanha
          </button>

          <span className="upload-note">
            Seus dados serão utilizados para realizar a análise da campanha.
          </span>
        </div>
      </section>
    </main>
  )
}

export default CorrectCampaign