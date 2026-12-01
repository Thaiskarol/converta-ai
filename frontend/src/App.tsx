import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useNavigate,
} from 'react-router-dom'

import Home from './pages/Home'
import CorrectCampaign from './pages/CorrectCampaign'
import CompareCampaign from './pages/CompareCampaign'
import Results from './pages/Results'
import CompareResults from './pages/CompareResults'

function AppRoutes() {
  const navigate = useNavigate()

  return (
    <Routes>
      <Route
        path="/"
        element={
          <Home
            onCorrigir={() => navigate('/corrigir')}
            onComparar={() => navigate('/comparar')}
          />
        }
      />

      <Route
        path="/corrigir"
        element={
          <CorrectCampaign
            onBack={() => navigate('/')}
            onAnalyze={() => navigate('/resultados')}
          />
        }
      />

      <Route
        path="/comparar"
        element={
          <CompareCampaign
            onBack={() => navigate('/')}
            onAnalyze={() => navigate('/comparar/resultados')}
          />
        }
      />

      <Route
        path="/resultados"
        element={
          <Results
            onBack={() => navigate('/')}
          />
        }
      />

      <Route
        path="/comparar/resultados"
        element={
          <CompareResults
            onBack={() => navigate('/comparar')}
          />
        }
      />

      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />
    </Routes>
  )
}

function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  )
}

export default App