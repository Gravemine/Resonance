import { Link } from 'react-router-dom'
import { useOnboarding } from '../context/OnboardingContext'
import MoodInput from '../components/MoodInput'
import SpotifySearch from '../components/SpotifySearch'
import './Discover.css'

export default function Discover() {
  const { selectedGenres, songs } = useOnboarding()

  const favouriteSongs = songs.filter(
    (song) => song.title.trim() && song.artist.trim(),
  )

  return (
    <div className="discover-page">
      <aside className="discover-sidebar">
        <Link to="/discover" className="discover-logo">
          resonance<span>.</span>
        </Link>

        <div className="sidebar-label">YOUR SPACE</div>

        <nav className="discover-nav">
          <Link to="/discover" className="nav-item active">
            <span className="nav-icon">⌕</span>
            Discover
          </Link>

          <Link to="/onboarding/profile" className="nav-item">
            <span className="nav-icon">◈</span>
            Taste profile
          </Link>

          <Link to="/onboarding/profile?edit=songs" className="nav-item">
            <span className="nav-icon">♫</span>
            Favourite songs
          </Link>
        </nav>

        <div className="sidebar-divider" />

        <div className="sidebar-section">
          <div className="sidebar-label">YOUR MUSICAL TASTE</div>

          {selectedGenres.length > 0 ? (
            <div className="sidebar-genres">
              {selectedGenres.map((genre) => (
                <span key={genre}>{genre}</span>
              ))}
            </div>
          ) : (
            <p className="sidebar-empty">No genres selected yet.</p>
          )}
        </div>

        <div className="sidebar-bottom">
          <div className="sidebar-profile">
            <div className="profile-avatar">R</div>
            <div>
              <strong>Your profile</strong>
              <span>{favouriteSongs.length} favourite songs</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="discover-main">
        <header className="discover-topbar">
          <span>YOUR PERSONAL MUSIC SPACE</span>
          <div className="topbar-status">
            <span className="status-dot" />
            Music discovery
          </div>
        </header>

        <div className="discover-content">
          <section className="discover-intro">
            <span className="eyebrow">WELCOME TO RESONANCE</span>
            <h1>
              Find music that
              <br />
              <span>feels like you.</span>
            </h1>
            <p>
              Describe what is going through your mind.
              We'll help you find the music that belongs there.
            </p>
          </section>

          <div className="discover-divider" />

          <MoodInput />

          <div className="manual-search-section">
            <div className="manual-search-heading">
              <div>
                <span className="eyebrow">ALREADY KNOW WHAT YOU WANT?</span>
                <h2>Explore Spotify</h2>
                <p>Search directly for an artist, song or album.</p>
              </div>
            </div>

            <SpotifySearch />
          </div>
        </div>

        <footer className="discover-footer">
          <span>resonance.</span>
          <span>Discover beyond your usual listening.</span>
        </footer>
      </main>
    </div>
  )
}
