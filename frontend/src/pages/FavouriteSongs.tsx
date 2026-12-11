
import { useOnboarding } from '../context/OnboardingContext'
import { useNavigate } from 'react-router-dom'

export default function FavouriteSongs() {
  const { songs, setSongs } = useOnboarding()
  const navigate = useNavigate()

  function updateSong(
    id: number,
    field: 'title' | 'artist',
    value: string,
  ) {
    setSongs(
      songs.map((song) =>
        song.id === id ? { ...song, [field]: value } : song,
      ),
    )
  }

  function addSong() {
    if (songs.length >= 3) return

    const nextId = Math.max(0, ...songs.map((song) => song.id)) + 1

    setSongs([
      ...songs,
      { id: nextId, title: '', artist: '' },
    ])
  }

  function removeSong(id: number) {
    setSongs(songs.filter((song) => song.id !== id))
  }

  function skipSongs() {
    setSongs([])
    navigate('/onboarding/profile')
  }

  function continueOnboarding() {
    const completedSongs = songs.filter(
      (song) => song.title.trim() && song.artist.trim(),
    )

    if (songs.some((song) => {
      const hasTitle = song.title.trim().length > 0
      const hasArtist = song.artist.trim().length > 0
      return hasTitle !== hasArtist
    })) {
      alert('Please enter both the song title and artist, or remove the incomplete entry.')
      return
    }

    setSongs(completedSongs)
    navigate('/onboarding/profile')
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
          <span>STEP 2 OF 3</span>
        </div>

        <div className="progress-track">
          <div className="progress-fill step-two" />
        </div>

        <div className="onboarding-heading">
          <span className="eyebrow">A LITTLE MORE ABOUT YOUR TASTE</span>

          <h1>
            Which songs
            <br />
            <span>mean something to you?</span>
          </h1>

          <p>
            Add up to three songs you love. They can be old favourites,
            recent discoveries, or songs you never get tired of.
          </p>
        </div>

        <div className="songs-section">
          <div className="section-heading">
            <h2>Your favourite songs</h2>
            <span>{songs.length} of 3 slots</span>
          </div>

          {songs.length === 0 && (
            <div className="empty-songs">
              <p>You haven't added any songs yet.</p>
              <span>You can still continue without them.</span>
            </div>
          )}

          <div className="song-list">
            {songs.map((song, index) => (
              <div className="song-card" key={song.id}>
                <div className="song-card-header">
                  <span className="song-number">SONG {index + 1}</span>

                  <button
                    className="remove-song"
                    type="button"
                    onClick={() => removeSong(song.id)}
                  >
                    Remove
                  </button>
                </div>

                <div className="song-fields">
                  <label>
                    Song title
                    <input
                      type="text"
                      value={song.title}
                      onChange={(event) =>
                        updateSong(song.id, 'title', event.target.value)
                      }
                      placeholder="e.g. Creep"
                    />
                  </label>

                  <label>
                    Artist
                    <input
                      type="text"
                      value={song.artist}
                      onChange={(event) =>
                        updateSong(song.id, 'artist', event.target.value)
                      }
                      placeholder="e.g. Radiohead"
                    />
                  </label>
                </div>
              </div>
            ))}
          </div>

          {songs.length < 3 && (
            <button
              className="add-song-button"
              type="button"
              onClick={addSong}
            >
              + Add another song
            </button>
          )}
        </div>

        <div className="onboarding-footer">
          <button
            className="back-button"
            type="button"
            onClick={() => navigate('/onboarding/genres')}
          >
            ← Back
          </button>

          <div className="song-actions">
            <button
              className="skip-button"
              type="button"
              onClick={skipSongs}
            >
              Skip for now
            </button>

            <button
              className="continue-button"
              type="button"
              onClick={continueOnboarding}
            >
              Continue <span>→</span>
            </button>
          </div>
        </div>

        <p className="onboarding-note">
          Your taste can change. Your profile will grow with you.
        </p>
      </section>
    </main>
  )
}
