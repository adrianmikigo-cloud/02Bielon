import fs from "node:fs";
import path from "node:path";
import { app, BrowserWindow, clipboard, dialog, ipcMain, shell } from "electron";

import { DEFAULT_QUALITIES, DownloadManager } from "./downloader";
import { HistoryStore } from "./history-store";
import { DownloadJobSnapshot, HistoryEntry } from "./types";

let mainWindow: BrowserWindow | null = null;
let store: HistoryStore;
let manager: DownloadManager;

function getDefaultOutputDir(): string {
  const videos = app.getPath("videos");
  const target = path.join(videos, "TikTok LIVE Downloads");
  fs.mkdirSync(target, { recursive: true });
  return target;
}

function createWindow(): void {
  const iconPath = path.join(app.getAppPath(), "build", "icon.png");
  mainWindow = new BrowserWindow({
    width: 1120,
    height: 780,
    minWidth: 920,
    minHeight: 640,
    backgroundColor: "#090b12",
    title: "TikTok LIVE Video Downloader — Windows",
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "..", "preload", "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
    },
  });

  mainWindow.loadFile(path.join(__dirname, "..", "renderer", "index.html"));
  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

function registerIpc(): void {
  ipcMain.handle("app:get-state", () => {
    return {
      settings: store.getSettings(),
      jobs: manager.getJobs(),
      history: store.getHistory(),
      qualities: DEFAULT_QUALITIES,
      tools: manager.getToolStatus(),
      version: app.getVersion(),
    };
  });

  ipcMain.handle("app:read-clipboard", () => {
    return clipboard.readText().trim();
  });

  ipcMain.handle("app:probe-url", async (_evt, url: string) => {
    return manager.probeUrl(url);
  });

  ipcMain.handle("app:start-download", async (_evt, payload: {
    url: string;
    qualityId?: string;
    title?: string;
    username?: string;
  }) => {
    const settings = store.getSettings();
    if (payload.qualityId) {
      store.updateSettings({ defaultQualityId: payload.qualityId });
    }
    return manager.enqueueDownload({
      url: payload.url,
      qualityId: payload.qualityId || settings.defaultQualityId,
      outputDir: settings.outputDir,
      title: payload.title,
      username: payload.username,
    });
  });

  ipcMain.handle("app:cancel-download", (_evt, id: string) => {
    return manager.cancelDownload(id);
  });

  ipcMain.handle("app:stop-and-save", (_evt, id: string) => {
    return manager.stopAndSave(id);
  });

  ipcMain.handle("app:choose-folder", async () => {
    const res = await dialog.showOpenDialog(mainWindow || undefined!, {
      title: "Wybierz katalog zapisu nagrań MP4",
      defaultPath: store.getSettings().outputDir,
      properties: ["openDirectory", "createDirectory"],
    });
    if (res.canceled || res.filePaths.length === 0) {
      return store.getSettings();
    }
    return store.updateSettings({ outputDir: res.filePaths[0] });
  });

  ipcMain.handle("app:open-folder", async (_evt, specificPath?: string) => {
    const target = specificPath || store.getSettings().outputDir;
    if (specificPath && fs.existsSync(specificPath) && fs.statSync(specificPath).isFile()) {
      shell.showItemInFolder(specificPath);
      return true;
    }
    fs.mkdirSync(target, { recursive: true });
    const err = await shell.openPath(target);
    return err === "";
  });

  ipcMain.handle("app:open-file", async (_evt, filePath: string) => {
    if (!fs.existsSync(filePath)) return false;
    const err = await shell.openPath(filePath);
    return err === "";
  });

  ipcMain.handle("app:remove-history", (_evt, id: string) => {
    return store.removeHistory(id);
  });

  ipcMain.handle("app:clear-history", () => {
    return store.clearHistory();
  });
}

app.whenReady().then(() => {
  const dataDir = path.join(app.getPath("userData"), "data");
  store = new HistoryStore(dataDir, getDefaultOutputDir());
  manager = new DownloadManager({
    store,
    resourcesDir: process.resourcesPath,
  });

  manager.on("job-updated", (job: DownloadJobSnapshot) => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send("download:progress", job);
    }
  });

  manager.on("history-updated", (history: HistoryEntry[]) => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send("history:updated", history);
    }
  });

  registerIpc();
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
