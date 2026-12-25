import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { AppLayout } from './components/AppLayout'
import { AuthProvider } from './context/AuthContext'
import { MatchProvider } from './context/MatchContext'
import { AdminPage } from './pages/AdminPage'
import { ArchiveDetailPage } from './pages/ArchiveDetailPage'
import { ArchivesPage } from './pages/ArchivesPage'
import { AskAiPage } from './pages/AskAiPage'
import { FanZonePage } from './pages/FanZonePage'
import { HomePage } from './pages/HomePage'
import { ImagesPage } from './pages/ImagesPage'
import { LeaderboardPage } from './pages/LeaderboardPage'
import { LiveMatchPage } from './pages/LiveMatchPage'
import { LiveScoresPage } from './pages/LiveScoresPage'
import { LoginPage } from './pages/LoginPage'
import { PlayerProfilePage } from './pages/PlayerProfilePage'
import { PredictionsPage } from './pages/PredictionsPage'
import { ProfilePage } from './pages/ProfilePage'
import { SchedulePage } from './pages/SchedulePage'
import { SignupPage } from './pages/SignupPage'
import { TeamDetailPage } from './pages/TeamDetailPage'
import { TeamsPage } from './pages/TeamsPage'

export function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <MatchProvider>
          <AppLayout>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/teams" element={<TeamsPage />} />
              <Route path="/teams/:id" element={<TeamDetailPage />} />
              <Route path="/players/:id" element={<PlayerProfilePage />} />
              <Route path="/live-scores" element={<LiveScoresPage />} />
              <Route path="/live" element={<LiveMatchPage />} />
              <Route path="/schedule" element={<SchedulePage />} />
              <Route path="/archives" element={<ArchivesPage />} />
              <Route path="/archives/:id" element={<ArchiveDetailPage />} />
              <Route path="/images" element={<ImagesPage />} />
              <Route path="/predictions" element={<PredictionsPage />} />
              <Route path="/leaderboard" element={<LeaderboardPage />} />
              <Route path="/fan-zone" element={<FanZonePage />} />
              <Route path="/ask-ai" element={<AskAiPage />} />
              <Route path="/profile" element={<ProfilePage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/signup" element={<SignupPage />} />
              <Route path="/admin" element={<AdminPage />} />
            </Routes>
          </AppLayout>
        </MatchProvider>
      </AuthProvider>
    </BrowserRouter>
  )
}

export default App
