const API_BASE_URL = ''

export type User = {
  id: string
  username: string | null
  created_at: string
}

export type FavouriteSong = {
  title: string
  artist: string
}

export type OnboardingData = {
  genres: string[]
  favourite_songs: FavouriteSong[]
}

export async function createUser(): Promise<User> {
  const response = await fetch(`${API_BASE_URL}/api/users/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({}),
  })

  if (!response.ok) {
    throw new Error('Could not create user.')
  }

  return response.json()
}

export async function saveOnboarding(
  userId: string,
  data: OnboardingData,
) {
  const response = await fetch(
    `${API_BASE_URL}/api/onboarding/${userId}`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    },
  )

  if (!response.ok) {
    throw new Error('Could not save onboarding information.')
  }

  return response.json()
}
