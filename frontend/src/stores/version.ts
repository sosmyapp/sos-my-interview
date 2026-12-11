import { defineStore } from 'pinia'
import { api } from '../api'
import type { LatestVersion, Release } from '../types'

export type VersionStatus = '' | 'checking' | 'upToDate' | 'newer' | 'failed'

/** The version running, and whether a later one has been released. */
export const useVersionStore = defineStore('version', {
  state: () => ({
    // Empty while unknown.
    current: '',
    status: '' as VersionStatus,
    latest: null as Release | null,
    error: '',
    // The desktop app is downloading the update; it restarts when done.
    installing: false,
  }),
  actions: {
    async load() {
      try {
        this.current = (await api<{ version: string }>('/version')).version
      } catch {
        // Left unknown; the page shows nothing in its place.
      }
    },
    /** Only when the user asks: it is a request to GitHub. The desktop app is asked itself, since
     * it is the one that installs the update; elsewhere the backend asks GitHub. */
    async check() {
      this.status = 'checking'
      this.error = ''
      try {
        this.latest = await findRelease()
        this.status = this.latest ? 'newer' : 'upToDate'
      } catch (e) {
        this.error = (e as Error).message
        this.status = 'failed'
      }
    },
    /** In the desktop app: install the update and restart, or open its download page. */
    async install() {
      this.installing = true
      this.error = ''
      try {
        await window.desktop?.installUpdate?.()
      } catch (e) {
        this.error = (e as Error).message
      } finally {
        this.installing = false
      }
    },
  },
})

async function findRelease(): Promise<Release | null> {
  const desktop = typeof window === 'undefined' ? undefined : window.desktop
  if (desktop?.checkForUpdates) {
    const found = await desktop.checkForUpdates()
    return found && { version: found.version, url: null, installable: found.installable }
  }
  const latest = await api<LatestVersion>('/version/latest')
  return latest.newer ? { version: latest.version, url: latest.url, installable: false } : null
}
