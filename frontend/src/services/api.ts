const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export type Sinal = {
  variavel: string
  nome: string
  media_clientes_em_risco: number
  media_quem_compra: number
  diferenca_pct: number
  dica: string
}

export type ResumoGrupo = {
  grupo: string
  clientes: number
  em_risco: number
  pct_risco: number
}

export type Analise = {
  arquivo: string
  resumo: {
    clientes_analisados: number
    em_risco: number
    fora_de_risco: number
    pct_risco: number
    nivel: 'baixo' | 'moderado' | 'alto'
    risco_medio: number
    investimento_em_risco: number
  }
  sinais: Sinal[]
  principais_sinais: Sinal[]
  recomendacoes: string[]
  por_canal: ResumoGrupo[]
  por_tipo: ResumoGrupo[]
}

export type Comparacao = {
  campanha_a: Analise
  campanha_b: Analise
  melhor: 'A' | 'B' | null
  diferenca_pp: number
  mensagem: string
}

async function enviar<T>(rota: string, dados: FormData): Promise<T> {
  let resposta: Response
  try {
    resposta = await fetch(`${API_URL}${rota}`, { method: 'POST', body: dados })
  } catch {
    throw new Error('Não foi possível conectar à API. Verifique se o backend está rodando.')
  }

  const corpo = await resposta.json().catch(() => null)

  if (!resposta.ok) {
    const detalhe = corpo?.detail
    throw new Error(
      typeof detalhe === 'string' ? detalhe : `Erro ${resposta.status} ao analisar a planilha.`,
    )
  }
  return corpo as T
}

export function enviarParaAnalise(arquivo: File) {
  const dados = new FormData()
  dados.append('arquivo', arquivo) // mesmo nome do parâmetro no app.py
  return enviar<Analise>('/analisar', dados)
}

export function enviarParaComparacao(a: File, b: File) {
  const dados = new FormData()
  dados.append('campanha_a', a)
  dados.append('campanha_b', b)
  return enviar<Comparacao>('/comparar', dados)
}

export const formatarNumero = (n: number) => n.toLocaleString('pt-BR')
export const formatarPct = (n: number) =>
  `${n.toLocaleString('pt-BR', { maximumFractionDigits: 1 })}%`
export const formatarDinheiro = (n: number) =>
  n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
