
import type { SpotifyTrack } from './spotify'

const API_BASE_URL = ''

export type MoodAnalysis = {
  summary: string
  emotional_state: string[]
  energy_level: string
  emotional_valence: string
  desired_experience: string[]
  musical_characteristics: string[]
}

export type MusicalDirection = {
  summary: string
  preferred_characteristics: string[]
  characteristics_to_avoid: string[]
  discovery_direction: string[]
  reasoning: string
}

export type RecommendationResponse = {
  mood_analysis: MoodAnalysis
  musical_direction: MusicalDirection
}

export type TrackRanking = {
  score: number
  mood_score: number
  taste_score: number
  metadata_available: boolean
  usable_tag_count: number
}

export type TrackDiscovery = {
  artist_name: string
  artist_score: number
  ranking: TrackRanking
  metadata_scope: 'recording-level' | 'artist-level'
}

export type RecommendedTrack = SpotifyTrack & {
  musicbrainz_id?: string
  discovery?: TrackDiscovery
}

export type SpotifyStatus =
  | 'available'
  | 'rate_limited'
  | 'no_matches'

export type TrackRecommendationResponse = {
  mood_analysis: MoodAnalysis
  musical_direction: MusicalDirection
  tracks: RecommendedTrack[]
  spotify_status: SpotifyStatus
  retry_after_seconds: number | null
}

export async function getRecommendations(
  userId: string,
  description: string,
): Promise<RecommendationResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/recommendations/direction`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        description,
      }),
    },
  )

  if (!response.ok) {
    throw new Error('Could not generate recommendations.')
  }

  return response.json()
}

export async function getRecommendedTracks(
  userId: string,
  description: string,
): Promise<TrackRecommendationResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/recommendations/tracks`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        description,
      }),
    },
  )

  if (!response.ok) {
    throw new Error('Could not retrieve music recommendations.')
  }

  return response.json()
}
