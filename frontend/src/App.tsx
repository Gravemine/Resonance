import './App.css'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import { OnboardingProvider } from './context/OnboardingContext'
import GenreSelection from './pages/GenreSelection'
import FavouriteSongs from './pages/FavouriteSongs'
import TasteProfile from './pages/TasteProfile'
import Discover from './pages/Discover'

function App() {
  return (
    <OnboardingProvider>
      <BrowserRouter>
        <Routes>
          <Route
            path="/"
            element={<Navigate to="/onboarding/genres" replace />}
          />

          <Route
            path="/onboarding/genres"
            element={<GenreSelection />}
          />

          <Route
            path="/onboarding/songs"
            element={<FavouriteSongs />}
          />

          <Route
            path="/onboarding/profile"
            element={<TasteProfile />}
          />

          <Route
            path="/discover"
            element={<Discover />}
          />

          <Route
            path="*"
            element={<Navigate to="/onboarding/genres" replace />}
          />
        </Routes>
      </BrowserRouter>
    </OnboardingProvider>
  )
}

export default App
