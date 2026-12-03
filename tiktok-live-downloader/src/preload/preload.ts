import { contextBridge, ipcRenderer } from "electron";
import type { DownloadJobSnapshot, HistoryEntry } from "../main/types";

const api = {
  getState: () => ipcRenderer.invoke("app:get-state"),
  readClipboard: () => ipcRenderer.invoke("app:read-clipboard") as Promise<string>,
  probeUrl: (url: string) => ipcRenderer.invoke("app:probe-url", url),
  startDownload: (payload: { url: string; qualityId?: string; title?: string; username?: string }) =>
    ipcRenderer.invoke("app:start-download", payload),
  cancelDownload: (id: string) => ipcRenderer.invoke("app:cancel-download", id) as Promise<boolean>,
  stopAndSave: (id: string) => ipcRenderer.invoke("app:stop-and-save", id) as Promise<boolean>,
  chooseFolder: () => ipcRenderer.invoke("app:choose-folder"),
  openFolder: (specificPath?: string) => ipcRenderer.invoke("app:open-folder", specificPath) as Promise<boolean>,
  openFile: (filePath: string) => ipcRenderer.invoke("app:open-file", filePath) as Promise<boolean>,
  removeHistory: (id: string) => ipcRenderer.invoke("app:remove-history", id) as Promise<HistoryEntry[]>,
  clearHistory: () => ipcRenderer.invoke("app:clear-history") as Promise<HistoryEntry[]>,
  onDownloadProgress: (cb: (job: DownloadJobSnapshot) => void) => {
    const handler = (_evt: Electron.IpcRendererEvent, job: DownloadJobSnapshot) => cb(job);
    ipcRenderer.on("download:progress", handler);
    return () => ipcRenderer.removeListener("download:progress", handler);
  },
  onHistoryUpdated: (cb: (history: HistoryEntry[]) => void) => {
    const handler = (_evt: Electron.IpcRendererEvent, history: HistoryEntry[]) => cb(history);
    ipcRenderer.on("history:updated", handler);
    return () => ipcRenderer.removeListener("history:updated", handler);
  },
};

contextBridge.exposeInMainWorld("tiktokDownloader", api);
