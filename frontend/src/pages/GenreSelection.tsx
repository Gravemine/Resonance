
import { useOnboarding } from '../context/OnboardingContext'
import { useNavigate } from 'react-router-dom'

const genres = [
  'Alternative Rock',
  'Indie Rock',
  'Post-Punk',
  'Post-Rock',
  'Progressive Rock',
  'Metal',
  'Progressive Metal',
  'Black Metal',
  'Shoegaze',
  'Dream Pop',
  'Electronic',
  'Ambient',
  'Synthwave',
  'Hip-Hop',
  'Jazz',
  'Classical',
  'R&B',
  'Pop',
  'Folk',
  'Punk',
  'Industrial',
  'Trip-Hop',
  'Chinese Rock',
  'Other',
]

export default function GenreSelection() {
  const { selectedGenres, setSelectedGenres } = useOnboarding()
  const navigate = useNavigate()

  function toggleGenre(genre: string) {
    setSelectedGenres(
      selectedGenres.includes(genre)
        ? selectedGenres.filter((item) => item !== genre)
        : [...selectedGenres, genre],
    )
  }

  return (
    <main className="app">
      <nav className="navbar">
        <a className="logo" href="/">resonance<span>.</span></a>
        <span className="onboarding-label">GETTING STARTED</span>
      </nav>

      <section className="onboarding">
        <div className="progress-info">
          <span>YOUR MUSICAL IDENTITY</span>
          <span>STEP 1 OF 3</span>
        </div>

        <div className="progress-track">
          <div className="progress-fill" />
        </div>

        <div className="onboarding-heading">
          <span className="eyebrow">LET'S GET TO KNOW YOU</span>

          <h1>
            What do you
            <br />
            <span>love listening to?</span>
          </h1>

          <p>
            Music is personal. Tell us which genres you enjoy,
            so we can discover music that feels right for you.
          </p>
        </div>

        <div className="genre-section">
          <div className="section-heading">
            <h2>Choose your genres</h2>
            <span>{selectedGenres.length} selected</span>
          </div>

          <div className="genre-grid">
            {genres.map((genre) => {
              const selected = selectedGenres.includes(genre)

              return (
                <button
                  key={genre}
                  type="button"
                  className={`genre-card ${selected ? 'selected' : ''}`}
                  onClick={() => toggleGenre(genre)}
                  aria-pressed={selected}
                >
                  <span>{genre}</span>
                  <span className="genre-check">
                    {selected ? '✓' : '+'}
                  </span>
                </button>
              )
            })}
          </div>
        </div>

        <div className="onboarding-footer">
          <button
            className="skip-button"
            type="button"
            onClick={() => navigate('/onboarding/songs')}
          >
            Skip for now
          </button>

          <button
            className="continue-button"
            type="button"
            onClick={() => navigate('/onboarding/songs')}
          >
            Continue <span>→</span>
          </button>
        </div>

        <p className="onboarding-note">
          Your taste can change. Your profile will grow with you.
        </p>
      </section>
    </main>
  )
}
