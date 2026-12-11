
import { useState } from 'react'
import { useNavigate, Link, useSearchParams } from 'react-router-dom'

import { useOnboarding } from '../context/OnboardingContext'
import { createUser, saveOnboarding } from '../services/api'
import './TasteProfile.css'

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

export default function TasteProfile() {
  const {
    user,
    setUser,
    selectedGenres,
    setSelectedGenres,
    songs,
    setSongs,
  } = useOnboarding()

  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  const [editingGenres, setEditingGenres] = useState(
    searchParams.get('edit') === 'genres',
  )

  const [editingSongs, setEditingSongs] = useState(
    searchParams.get('edit') === 'songs',
  )

  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const favouriteSongs = songs.filter(
    (song) => song.title.trim() && song.artist.trim(),
  )

  function toggleGenre(genre: string) {
    setSelectedGenres((current) =>
      current.includes(genre)
        ? current.filter((item) => item !== genre)
        : [...current, genre],
    )

    setSuccess('')
  }

  function updateSong(
    id: number,
    field: 'title' | 'artist',
    value: string,
  ) {
    setSongs((current) =>
      current.map((song) =>
        song.id === id ? { ...song, [field]: value } : song,
      ),
    )

    setSuccess('')
  }

  function addSong() {
    if (songs.length >= 3) return

    const nextId = Math.max(0, ...songs.map((song) => song.id)) + 1

    setSongs((current) => [
      ...current,
      { id: nextId, title: '', artist: '' },
    ])

    setSuccess('')
  }

  function removeSong(id: number) {
    setSongs((current) =>
      current.filter((song) => song.id !== id),
    )

    setSuccess('')
  }

  async function handleSave() {
    setSaving(true)
    setError('')
    setSuccess('')

    try {
      const incompleteSong = songs.some((song) => {
        const hasTitle = song.title.trim().length > 0
        const hasArtist = song.artist.trim().length > 0

        return hasTitle !== hasArtist
      })

      if (incompleteSong) {
        setError(
          'Please enter both the song title and artist, or remove the incomplete entry.',
        )
        return
      }

      let currentUser = user

      if (!currentUser) {
        currentUser = await createUser()
        setUser(currentUser)
      }

      const completedSongs = songs
        .filter((song) => song.title.trim() && song.artist.trim())
        .map((song) => ({
          title: song.title.trim(),
          artist: song.artist.trim(),
        }))

      await saveOnboarding(currentUser.id, {
        genres: selectedGenres,
        favourite_songs: completedSongs,
      })

      setSongs((current) =>
        current.filter(
          (song) => song.title.trim() && song.artist.trim(),
        ),
      )

      setEditingGenres(false)
      setEditingSongs(false)

      if (user) {
        setSuccess('Your musical preferences have been saved.')
      } else {
        navigate('/discover')
      }
    } catch (err) {
      console.error(err)

      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong. Please try again.',
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <main className="profile-page">
      <nav className="profile-navbar">
        <Link to="/discover" className="profile-logo">
          resonance<span>.</span>
        </Link>

        <span>YOUR MUSICAL IDENTITY</span>
      </nav>

      <section className="profile-content">
        <header className="profile-hero">
          <span className="eyebrow">YOUR TASTE, YOUR IDENTITY</span>

          <h1>
            A taste that's
            <br />
            <span>entirely yours.</span>
          </h1>

          <p>
            Your musical profile starts with the music you love.
            Keep it updated as your taste changes and discover
            something new.
          </p>
        </header>

        <div className="profile-stats">
          <div className="profile-stat">
            <strong>
              {selectedGenres.length.toString().padStart(2, '0')}
            </strong>
            <span>Genres selected</span>
          </div>

          <div className="profile-stat">
            <strong>
              {favouriteSongs.length.toString().padStart(2, '0')}
            </strong>
            <span>Favourite songs</span>
          </div>
        </div>

        <section className="profile-section">
          <div className="profile-section-heading">
            <div>
              <span className="eyebrow">01 / MUSICAL INTERESTS</span>
              <h2>Your genres</h2>
            </div>

            <button
              className="profile-edit-button"
              type="button"
              onClick={() => {
                setEditingGenres((current) => !current)
                setSuccess('')
                setError('')
              }}
            >
              {editingGenres ? 'Close ↑' : 'Edit ↗'}
            </button>
          </div>

          {selectedGenres.length > 0 ? (
            <div className="profile-genre-list">
              {selectedGenres.map((genre) => (
                <span key={genre}>{genre}</span>
              ))}
            </div>
          ) : (
            <p className="profile-empty">
              No genres selected yet.
            </p>
          )}

          {editingGenres && (
            <div className="profile-editor">
              <div className="profile-editor-heading">
                <strong>Choose your genres</strong>
                <span>{selectedGenres.length} selected</span>
              </div>

              <div className="profile-genre-editor">
                {genres.map((genre) => {
                  const selected = selectedGenres.includes(genre)

                  return (
                    <button
                      key={genre}
                      type="button"
                      className={`profile-genre-option ${
                        selected ? 'selected' : ''
                      }`}
                      onClick={() => toggleGenre(genre)}
                      aria-pressed={selected}
                    >
                      {genre}
                      <span>{selected ? '✓' : '+'}</span>
                    </button>
                  )
                })}
              </div>
            </div>
          )}
        </section>

        <section className="profile-section">
          <div className="profile-section-heading">
            <div>
              <span className="eyebrow">02 / PERSONAL FAVOURITES</span>
              <h2>Songs that matter to you</h2>
            </div>

            <button
              className="profile-edit-button"
              type="button"
              onClick={() => {
                setEditingSongs((current) => !current)
                setSuccess('')
                setError('')
              }}
            >
              {editingSongs ? 'Close ↑' : 'Edit ↗'}
            </button>
          </div>

          {favouriteSongs.length > 0 ? (
            <div className="profile-song-list">
              {favouriteSongs.map((song, index) => (
                <article className="profile-song" key={song.id}>
                  <div className="profile-song-art">♫</div>

                  <div className="profile-song-info">
                    <strong>{song.title}</strong>
                    <span>{song.artist}</span>
                  </div>

                  <span className="profile-song-number">
                    {String(index + 1).padStart(2, '0')}
                  </span>
                </article>
              ))}
            </div>
          ) : (
            <div className="profile-empty">
              No favourite songs added yet.
            </div>
          )}

          {editingSongs && (
            <div className="profile-editor">
              <div className="profile-editor-heading">
                <strong>Your favourite songs</strong>
                <span>{songs.length} of 3 slots</span>
              </div>

              {songs.length === 0 && (
                <p className="profile-editor-empty">
                  Add songs that represent your musical taste.
                </p>
              )}

              <div className="profile-song-editor">
                {songs.map((song, index) => (
                  <div
                    className="profile-song-edit-card"
                    key={song.id}
                  >
                    <div className="profile-song-edit-heading">
                      <span>SONG {index + 1}</span>

                      <button
                        type="button"
                        onClick={() => removeSong(song.id)}
                      >
                        Remove
                      </button>
                    </div>

                    <label>
                      Song title
                      <input
                        type="text"
                        value={song.title}
                        onChange={(event) =>
                          updateSong(
                            song.id,
                            'title',
                            event.target.value,
                          )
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
                          updateSong(
                            song.id,
                            'artist',
                            event.target.value,
                          )
                        }
                        placeholder="e.g. Radiohead"
                      />
                    </label>
                  </div>
                ))}
              </div>

              {songs.length < 3 && (
                <button
                  className="profile-add-song"
                  type="button"
                  onClick={addSong}
                >
                  + Add another song
                </button>
              )}
            </div>
          )}
        </section>

        <section className="profile-discovery">
          <span className="eyebrow">03 / THE JOURNEY AHEAD</span>

          <h2>Your profile will grow with you.</h2>

          <p>
            Your selections give Resonance a starting point.
            As you discover music and explore different moods,
            your musical profile can become more detailed.
          </p>

          <div className="profile-discovery-status">
            <span className="profile-status-dot" />
            Your preferences can be updated at any time.
          </div>
        </section>

        {error && (
          <p className="profile-error" role="alert">
            {error}
          </p>
        )}

        {success && (
          <p className="profile-success" role="status">
            {success}
          </p>
        )}

        <footer className="profile-footer">
          <button
            className="profile-back"
            type="button"
            onClick={() =>
              user
                ? navigate('/discover')
                : navigate('/onboarding/songs')
            }
            disabled={saving}
          >
            {user ? '← Discover' : '← Back'}
          </button>

          <button
            className="profile-finish"
            type="button"
            onClick={handleSave}
            disabled={saving}
          >
            {saving
              ? 'Saving...'
              : user
                ? 'Save changes'
                : 'Start discovering →'}
          </button>
        </footer>

        <p className="profile-note">
          Your taste is personal. Your discovery is endless.
        </p>
      </section>
    </main>
  )
}
