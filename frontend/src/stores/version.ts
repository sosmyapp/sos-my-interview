import { defineStore } from 'pinia'
import { api } from '../api'
import type { LatestVersion } from '../types'

export type VersionStatus = '' | 'checking' | 'upToDate' | 'newer' | 'failed'

/** The version running, and whether a later one has been released. */
export const useVersionStore = defineStore('version', {
  state: () => ({
    // Empty while unknown.
    current: '',
    status: '' as VersionStatus,
    latest: null as LatestVersion | null,
    error: '',
  }),
  actions: {
    async load() {
      try {
        this.current = (await api<{ version: string }>('/version')).version
      } catch {
        // Left unknown; the page shows nothing in its place.
      }
    },
    /** Only when the user asks: it is a request to GitHub. */
    async check() {
      this.status = 'checking'
      this.error = ''
      try {
        this.latest = await api<LatestVersion>('/version/latest')
        this.status = this.latest.newer ? 'newer' : 'upToDate'
      } catch (e) {
        this.error = (e as Error).message
        this.status = 'failed'
      }
    },
  },
})
