import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { api } from '../api'
import { useVersionStore } from './version'

vi.mock('../api', () => ({ api: vi.fn() }))

describe('the version', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.mocked(api).mockReset()
  })

  it('running is the one the backend reports', async () => {
    vi.mocked(api).mockResolvedValue({ version: '0.9.1' })
    const store = useVersionStore()
    await store.load()
    expect(api).toHaveBeenCalledWith('/version')
    expect(store.current).toBe('0.9.1')
  })

  it('stays unknown when the backend cannot say', async () => {
    vi.mocked(api).mockRejectedValue(new Error('offline'))
    const store = useVersionStore()
    await store.load()
    expect(store.current).toBe('')
  })

  it('offers a later release with its page', async () => {
    const latest = { version: '0.10.0', url: 'https://github.com/x/releases/tag/v0.10.0', newer: true }
    vi.mocked(api).mockResolvedValue(latest)
    const store = useVersionStore()
    await store.check()
    expect(api).toHaveBeenCalledWith('/version/latest')
    expect(store.status).toBe('newer')
    expect(store.latest).toEqual({ version: '0.10.0', url: latest.url, installable: false })
  })

  it('is up to date when no later release is out', async () => {
    vi.mocked(api).mockResolvedValue({ version: '0.9.1', url: '', newer: false })
    const store = useVersionStore()
    await store.check()
    expect(store.status).toBe('upToDate')
  })

  it('keeps the reason when the check fails', async () => {
    vi.mocked(api).mockRejectedValue(new Error('Could not reach GitHub'))
    const store = useVersionStore()
    await store.check()
    expect(store.status).toBe('failed')
    expect(store.error).toBe('Could not reach GitHub')
  })

  it('is checking while it waits for the reply', async () => {
    let reply = (_: unknown) => {}
    vi.mocked(api).mockReturnValue(new Promise((resolve) => (reply = resolve)))
    const store = useVersionStore()
    const check = store.check()
    expect(store.status).toBe('checking')
    reply({ version: '0.9.1', url: '', newer: false })
    await check
    expect(store.status).toBe('upToDate')
  })

  describe('in the desktop app', () => {
    const desktop = { checkForUpdates: vi.fn(), installUpdate: vi.fn() }

    beforeEach(() => {
      desktop.checkForUpdates.mockReset()
      desktop.installUpdate.mockReset()
      vi.stubGlobal('window', { desktop })
    })
    afterEach(() => {
      vi.unstubAllGlobals()
    })

    it('asks the app itself, which can install the update', async () => {
      desktop.checkForUpdates.mockResolvedValue({ version: '0.11.0', installable: true })
      const store = useVersionStore()
      await store.check()
      expect(api).not.toHaveBeenCalled()
      expect(store.status).toBe('newer')
      expect(store.latest).toEqual({ version: '0.11.0', url: null, installable: true })
    })

    it('is up to date when the app finds nothing newer', async () => {
      desktop.checkForUpdates.mockResolvedValue(null)
      const store = useVersionStore()
      await store.check()
      expect(store.status).toBe('upToDate')
    })

    it('installs the update through the app, and keeps the reason when it fails', async () => {
      desktop.installUpdate.mockRejectedValue(new Error('No space left'))
      const store = useVersionStore()
      const install = store.install()
      expect(store.installing).toBe(true)
      await install
      expect(desktop.installUpdate).toHaveBeenCalled()
      expect(store.installing).toBe(false)
      expect(store.error).toBe('No space left')
    })
  })
})
