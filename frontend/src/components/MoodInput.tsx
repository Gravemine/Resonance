
import { useState } from 'react'
import { useOnboarding } from '../context/OnboardingContext'
import { getRecommendedTracks } from '../services/recommendations'
import type {
  TrackRecommendationResponse,
} from '../services/recommendations'

type MoodGaugeProps = {
  title: string
  value: string
  levels: string[]
}

function MoodGauge({ title, value, levels }: MoodGaugeProps) {
  const normalisedValue = value.trim().toLowerCase()
  const activeIndex = levels.indexOf(normalisedValue)

  return (
    <div className="mood-gauge">
      <div className="mood-gauge-header">
        <span>{title}</span>
        <strong>{value || 'Not classified'}</strong>
      </div>

      <div
        className="mood-gauge-track"
        role="img"
        aria-label={`${title}: ${value || 'Not classified'}`}
      >
        {levels.map((level, index) => (
          <div
            key={level}
            className={`mood-gauge-segment ${
              index === activeIndex ? 'active' : ''
            }`}
          />
        ))}
      </div>

      <div className="mood-gauge-labels">
        {levels.map((level) => (
          <span key={level}>{level}</span>
        ))}
      </div>
    </div>
  )
}

function TagList({ items }: { items: string[] }) {
  if (!items.length) return null

  return (
    <div className="mood-tags">
      {items.map((item, index) => (
        <span className="mood-tag" key={`${item}-${index}`}>
          {item.replaceAll('_', ' ')}
        </span>
      ))}
    </div>
  )
}

function formatRetryTime(seconds: number | null) {
  if (seconds === null || seconds <= 0) {
    return 'Please try again later.'
  }

  const hours = Math.floor(seconds / 3600)
  const minutes = Math.ceil((seconds % 3600) / 60)

  if (hours > 0) {
    return `Estimated retry time: ${hours}h ${minutes}m.`
  }

  return `Estimated retry time: ${minutes}m.`
}

export default function MoodInput() {
  const { user } = useOnboarding()

  const [description, setDescription] = useState('')
  const [result, setResult] =
    useState<TrackRecommendationResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(
    event: React.FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault()

    if (!user?.id) {
      setError('Your user account could not be found.')
      return
    }

    if (description.trim().length < 3) {
      setError('Please describe how you feel in a little more detail.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const recommendations = await getRecommendedTracks(
        user.id,
        description.trim(),
      )

      setResult(recommendations)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  const mood = result?.mood_analysis
  const direction = result?.musical_direction

  return (
    <section className="mood-input-section">
      <div className="mood-input-heading">
        <span className="eyebrow">PERSONAL MUSIC DISCOVERY</span>
        <h2>What are you feeling?</h2>
        <p>
          Describe your mood, your situation, or the
          kind of atmosphere you're looking for.
        </p>
      </div>

      <form onSubmit={handleSubmit}>
        <textarea
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          placeholder="I'm feeling exhausted and want something atmospheric..."
          rows={5}
          maxLength={2000}
          disabled={loading}
        />

        <button
          type="submit"
          disabled={loading || description.trim().length < 3}
        >
          {loading ? 'Finding your music...' : 'Find my music'}
        </button>
      </form>

      {error && <p className="error-message">{error}</p>}

      {result && mood && direction && (
        <div className="mood-results">
          <div className="results-heading">
            <span className="eyebrow">YOUR LISTENING PROFILE</span>
            <h2>Your mood, understood.</h2>
            <p>{mood.summary}</p>
          </div>

          <div className="mood-dashboard">
            <div className="mood-panel">
              <h3>Mood analysis</h3>

              <MoodGauge
                title="Energy level"
                value={mood.energy_level}
                levels={['low', 'moderate', 'high']}
              />

              <MoodGauge
                title="Emotional valence"
                value={mood.emotional_valence}
                levels={['negative', 'neutral', 'positive']}
              />

              <div className="mood-detail">
                <h4>Emotional state</h4>
                <TagList items={mood.emotional_state} />
              </div>

              <div className="mood-detail">
                <h4>Desired experience</h4>
                <TagList items={mood.desired_experience} />
              </div>
            </div>

            <div className="mood-panel direction-panel">
              <h3>Musical direction</h3>
              <p className="direction-summary">
                {direction.summary}
              </p>

              <div className="mood-detail">
                <h4>Suggested characteristics</h4>
                <TagList items={direction.preferred_characteristics} />
              </div>

              <div className="mood-detail">
                <h4>Discovery genres</h4>
                <TagList items={direction.discovery_direction} />
              </div>

              {direction.characteristics_to_avoid.length > 0 && (
                <div className="mood-detail">
                  <h4>Characteristics to avoid</h4>
                  <TagList items={direction.characteristics_to_avoid} />
                </div>
              )}

              <div className="direction-reasoning">
                <h4>Why this direction?</h4>
                <p>{direction.reasoning}</p>
              </div>
            </div>
          </div>

          <div className="recommendations-heading">
            <span className="eyebrow">CURATED FOR YOUR MOOD</span>
            <h2>Your recommended songs</h2>
            <p>
              Music selected using your current musical direction
              and available taste preferences.
            </p>
          </div>

          {result.spotify_status === 'rate_limited' && (
            <div className="error-message" role="status">
              <strong>Spotify is temporarily rate-limiting requests.</strong>
              <p>
                Your mood analysis was successful, but Spotify
                could not provide tracks right now.
              </p>
              <p>
                {formatRetryTime(result.retry_after_seconds)}
              </p>
            </div>
          )}

          {result.spotify_status === 'no_matches' && (
            <p className="no-tracks" role="status">
              Spotify searches completed, but no suitable tracks
              were found. Try a different description.
            </p>
          )}

          {result.spotify_status === 'available' &&
            result.tracks.length > 0 && (
              <div className="spotify-results">
                {result.tracks.map((track) => (
                  <article className="spotify-track" key={track.id}>
                    {track.image ? (
                      <img
                        src={track.image}
                        alt={`${track.album} album artwork`}
                      />
                    ) : (
                      <div className="track-image-placeholder">
                        R.
                      </div>
                    )}

                    <div className="track-info">
                      <h3>{track.title}</h3>
                      <p>{track.artists.join(', ')}</p>
                      <span>{track.album}</span>

                      {track.discovery?.ranking?.metadata_available && (
                        <span className="track-match">
                          Direction match: {
                            Math.round(
                              track.discovery.ranking.mood_score * 100,
                            )
                          }%
                          {' · '}
                          {track.discovery.metadata_scope === 'artist-level'
                            ? 'Artist metadata'
                            : 'Track metadata'}
                        </span>
                      )}
                    </div>

                    {track.spotify_url && (
                      <a
                        href={track.spotify_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        Open in Spotify ↗
                      </a>
                    )}
                  </article>
                ))}
              </div>
            )}
        </div>
      )}
    </section>
  )
}
