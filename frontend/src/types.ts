export interface Question {
  id: number
  category: string
  text: string
  /** The job posting a tailored question was written for; null for common questions. */
  posting_id: number | null
}

export interface Resume {
  filename: string | null
  text: string
  updated_at: string
}

export interface Posting {
  id: number
  title: string
  url: string | null
  text: string
  created_at: string
  /** Résumé written for this posting; null means the common résumé is used. */
  resume_text: string | null
  resume_filename: string | null
  cover_letter_text: string | null
  cover_letter_filename: string | null
  company_info_text: string | null
  company_info_filename: string | null
  /** Questions the user can ask the interviewer; empty until written. */
  questions_to_ask: { question: string; reason: string }[]
  question_count: number
  warning: string | null
}

/** How an answer was spoken, measured from the audio by the local Whisper model. */
export interface Delivery {
  /** 0-100: how confidently the words were recognized, a proxy for clear pronunciation. */
  clarity: number
  unclearWords: string[]
  wordsPerMinute: number | null
}

/** One answered question (the picked one or a follow-up), as shown in a list. */
export interface Turn {
  question: string
  answer: string
  delivery: Delivery | null
  recordingUrl: string | null
  /** False when the camera was unavailable and only audio was recorded. */
  hasVideo: boolean
}

/** A turn of the interview in progress; keeps the audio for the speaking evaluation. */
export interface LiveTurn extends Turn {
  audio: Blob | null
}

export interface Correction {
  original: string
  improved: string
  explanation: string
}

/** English (sentences) and content feedback from the LLM. */
export interface Feedback {
  english: {
    grammar: number
    vocabulary: number
    naturalness: number
    summary: string
    corrections: Correction[]
  }
  content: {
    relevance: number
    structure: number
    specificity: number
    summary: string
    strengths: string[]
    improvements: string[]
  }
  better_answer: string
}

/** Feedback on how the answers sound, from a model that listened to the audio. */
export interface SpeakingFeedback {
  pronunciation: number
  intonation: number
  stress: number
  summary: string
  tips: { phrase: string; advice: string }[]
}

/** A saved attempt at one question. */
export interface AttemptSummary {
  id: number
  question_id: number
  question: string
  /** Title of the job posting the question belongs to; null for common questions. */
  posting_title: string | null
  /** ISO 8601 timestamp in UTC. */
  created_at: string
  english_score: number | null
  content_score: number | null
}

export interface AttemptDetail extends AttemptSummary {
  turns: {
    position: number
    question: string
    answer: string
    clarity: number | null
    unclear_words: string[]
    words_per_minute: number | null
    recording_url: string | null
    has_video: boolean
  }[]
  feedback: Feedback | null
  speaking: SpeakingFeedback | null
}

export type Difficulty = 'easy' | 'standard' | 'hard'

export type Phase = 'idle' | 'recording' | 'transcribing' | 'thinking' | 'done'

/** A theme of the pages by its daisyUI name; empty follows the system's light or dark mode. */
export type Theme = '' | 'sos' | 'sos-night'

/** The user's English as a CEFR level; empty when not chosen. */
export type EnglishLevel = '' | 'A2' | 'B1' | 'B2' | 'C1'

/** The AI model in use. The API key never reaches the page, only its last characters. */
export interface LLMSettings {
  model: string | null
  source: 'app' | 'env' | null
  key_hint: string | null
}

/** A model the app downloads on first use, and how far its download is. */
export interface ModelStatus {
  id: 'speech-to-text' | 'voice'
  label: string
  state: 'missing' | 'downloading' | 'ready' | 'error'
  /** Bytes on disk so far, and the expected size when it is known. */
  downloaded: number
  total: number | null
  error: string | null
}

/** A voice the interviewer can speak with. */
export interface VoiceStatus {
  id: string
  label: string
  chosen: boolean
}

/** Another app of the SOS series, as the site describes it. */
export interface OtherApp {
  slug: string
  name: string
  tagline: string
  summary: string
  url: string
  /** The image itself (a data address); null when it could not be loaded. */
  icon: string | null
  platforms: string[]
}

/** The latest release on GitHub. */
export interface LatestVersion {
  version: string
  /** The release page, where its changes are listed and the installers can be downloaded. */
  url: string
  /** Whether it is later than the version running. */
  newer: boolean
}

/** A newer release, and how to get it. */
export interface Release {
  version: string
  /** The page to download it from; null in the desktop app, which gets it itself. */
  url: string | null
  /** Whether the desktop app can install it and restart, rather than open its download page. */
  installable: boolean
}

declare global {
  interface Window {
    /** What the desktop app does for the page (see desktop/src/preload.ts); missing in a browser. */
    desktop?: {
      /** The newer release, if any, and whether the app can install it itself. */
      checkForUpdates?(): Promise<{ version: string; installable: boolean } | null>
      /** Installs the newer release and restarts, or opens its download page. */
      installUpdate?(): Promise<void>
    }
  }
}
