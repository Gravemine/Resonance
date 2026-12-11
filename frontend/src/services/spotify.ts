
const API_BASE_URL = ''

export type SpotifyTrack = {
  id: string
  title: string
  artists: string[]
  album: string
  image: string | null
  spotify_url: string
  uri: string
}

type SpotifySearchResponse = {
  total: number
  tracks: SpotifyTrack[]
}

export async function searchSpotify(
  query: string,
  limit: number = 10,
): Promise<SpotifyTrack[]> {
  const params = new URLSearchParams({
    q: query,
    limit: String(limit),
  })

  const response = await fetch(
    `${API_BASE_URL}/api/spotify/search?${params}`,
  )

  if (!response.ok) {
    throw new Error('Could not search Spotify.')
  }

  const data: SpotifySearchResponse = await response.json()

  return data.tracks
}
