// What the page may ask of the desktop app; in a browser `window.desktop` is missing.
import { contextBridge, ipcRenderer } from 'electron'

contextBridge.exposeInMainWorld('desktop', {
  checkForUpdates: (): Promise<{ version: string; installable: boolean } | null> => ipcRenderer.invoke('check-for-updates'),
  installUpdate: (): Promise<void> => ipcRenderer.invoke('install-update'),
})
