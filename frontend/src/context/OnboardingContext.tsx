
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

import type { ReactNode, Dispatch, SetStateAction } from 'react'
import type { User } from '../services/api'

export type FavouriteSong = {
  id: number
  title: string
  artist: string
}

type OnboardingContextType = {
  user: User | null
  setUser: Dispatch<SetStateAction<User | null>>

  selectedGenres: string[]
  setSelectedGenres: Dispatch<SetStateAction<string[]>>

  songs: FavouriteSong[]
  setSongs: Dispatch<SetStateAction<FavouriteSong[]>>
}

type SavedOnboardingState = {
  user: User | null
  selectedGenres: string[]
  songs: FavouriteSong[]
}

const STORAGE_KEY = 'resonance-onboarding'

function loadOnboardingState(): SavedOnboardingState {
  const defaultState: SavedOnboardingState = {
    user: null,
    selectedGenres: [],
    songs: [{ id: 1, title: '', artist: '' }],
  }

  try {
    const saved = localStorage.getItem(STORAGE_KEY)

    if (!saved) return defaultState

    const parsed = JSON.parse(saved)

    return {
      user: parsed.user ?? null,
      selectedGenres: Array.isArray(parsed.selectedGenres)
        ? parsed.selectedGenres
        : [],
      songs: Array.isArray(parsed.songs)
        ? parsed.songs
        : defaultState.songs,
    }
  } catch {
    return defaultState
  }
}

const OnboardingContext = createContext<
  OnboardingContextType | undefined
>(undefined)

export function OnboardingProvider({
  children,
}: {
  children: ReactNode
}) {
  const [initialState] = useState(loadOnboardingState)

  const [user, setUser] = useState<User | null>(
    initialState.user,
  )

  const [selectedGenres, setSelectedGenres] = useState<string[]>(
    initialState.selectedGenres,
  )

  const [songs, setSongs] = useState<FavouriteSong[]>(
    initialState.songs,
  )

  useEffect(() => {
    const savedState: SavedOnboardingState = {
      user,
      selectedGenres,
      songs,
    }

    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify(savedState),
      )
    } catch (error) {
      console.error('Could not save onboarding state:', error)
    }
  }, [user, selectedGenres, songs])

  return (
    <OnboardingContext.Provider
      value={{
        user,
        setUser,
        selectedGenres,
        setSelectedGenres,
        songs,
        setSongs,
      }}
    >
      {children}
    </OnboardingContext.Provider>
  )
}

export function useOnboarding() {
  const context = useContext(OnboardingContext)

  if (!context) {
    throw new Error(
      'useOnboarding must be used inside an OnboardingProvider',
    )
  }

  return context
}
