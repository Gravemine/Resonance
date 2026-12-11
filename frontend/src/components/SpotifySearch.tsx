
import { useState } from 'react'
import { searchSpotify } from '../services/spotify'
import type { SpotifyTrack } from '../services/spotify'

export default function SpotifySearch() {
  const [query, setQuery] = useState('')
  const [tracks, setTracks] = useState<SpotifyTrack[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSearch(event: React.FormEvent) {
    event.preventDefault()

    if (!query.trim()) return

    setLoading(true)
    setError('')
    setTracks([])

    try {
      const results = await searchSpotify(query.trim())
      setTracks(results)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong.',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="spotify-search">
      <h2>Find your next song</h2>

      <form onSubmit={handleSearch}>
        <input
          type="text"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search songs or artists..."
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Searching...' : 'Search Spotify'}
        </button>
      </form>

      {error && <p className="error-message">{error}</p>}

      {tracks.length > 0 && (
        <div className="spotify-results">
          {tracks.map((track) => (
            <article className="spotify-track" key={track.id}>
              {track.image && (
                <img
                  src={track.image}
                  alt={`${track.album} album artwork`}
                />
              )}

              <div className="track-info">
                <h3>{track.title}</h3>
                <p>{track.artists.join(', ')}</p>
                <span>{track.album}</span>
              </div>

              <a
                href={track.spotify_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                Open in Spotify
              </a>
            </article>
          ))}
        </div>
      )}

      {!loading && tracks.length === 0 && !error && (
        <p>Search for an artist or song to get started.</p>
      )}
    </section>
  )
}
