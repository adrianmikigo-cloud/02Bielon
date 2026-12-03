import fs from "node:fs";
import path from "node:path";
import { AppSettings, HistoryEntry } from "./types";

export class HistoryStore {
  private readonly settingsPath: string;
  private readonly historyPath: string;
  private settings: AppSettings;
  private history: HistoryEntry[];

  constructor(dataDir: string, defaultOutputDir: string) {
    fs.mkdirSync(dataDir, { recursive: true });
    this.settingsPath = path.join(dataDir, "settings.json");
    this.historyPath = path.join(dataDir, "history.json");

    this.settings = this.loadJson<AppSettings>(this.settingsPath, {
      outputDir: defaultOutputDir,
      defaultQualityId: "best",
      maxConcurrent: 3,
    });
    if (!this.settings.outputDir) {
      this.settings.outputDir = defaultOutputDir;
    }
    this.history = this.loadJson<HistoryEntry[]>(this.historyPath, []);
  }

  private loadJson<T>(filePath: string, fallback: T): T {
    try {
      if (fs.existsSync(filePath)) {
        return JSON.parse(fs.readFileSync(filePath, "utf-8")) as T;
      }
    } catch {
      // Ignore corrupt file and fall back cleanly
    }
    return fallback;
  }

  private saveJson(filePath: string, data: unknown): void {
    fs.mkdirSync(path.dirname(filePath), { recursive: true });
    fs.writeFileSync(filePath, JSON.stringify(data, null, 2), "utf-8");
  }

  getSettings(): AppSettings {
    return { ...this.settings };
  }

  updateSettings(patch: Partial<AppSettings>): AppSettings {
    this.settings = { ...this.settings, ...patch };
    this.saveJson(this.settingsPath, this.settings);
    return this.getSettings();
  }

  getHistory(): HistoryEntry[] {
    return [...this.history];
  }

  addHistory(entry: HistoryEntry): HistoryEntry[] {
    this.history = [entry, ...this.history.filter((h) => h.id !== entry.id)].slice(0, 300);
    this.saveJson(this.historyPath, this.history);
    return this.getHistory();
  }

  removeHistory(id: string): HistoryEntry[] {
    this.history = this.history.filter((h) => h.id !== id);
    this.saveJson(this.historyPath, this.history);
    return this.getHistory();
  }

  clearHistory(): HistoryEntry[] {
    this.history = [];
    this.saveJson(this.historyPath, this.history);
    return [];
  }
}
