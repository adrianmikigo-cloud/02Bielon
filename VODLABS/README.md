# VodLabs Recorder — jak nagrywać

[VodLabs Recorder](https://github.com/vodlabs-io/recorder) (v0.0.32) to darmowy
program do automatycznego nagrywania transmisji live z TikTok, Twitch, YouTube,
Kick i ~50 innych platform. Licencja: **PolyForm Noncommercial 1.0.0** — użycie
niekomercyjne.

## Stan w tym repozytorium

- CLI `vod` i daemon `vlrecd` są zainstalowane w sandboxie Areny
  (`~/.local/bin/vod`, `~/.local/bin/vlrecd`), `vod health` zwraca `ok`.
- **Nagrywanie w sandboxie nie działa**: firewall sesji przepuszcza tylko GitHub,
  npm i PyPI, więc `api.vodlabs.io`, `nats.vodlabs.io` oraz strony platform
  odpowiadają `EOF`. Tego ograniczenia nie da się obejść z wnętrza sesji.

## Trzy działające drogi

### 1. Twój komputer (najprościej)

| System | Plik |
| --- | --- |
| Windows 11 x64 | `VodLabs-Recorder-Windows-x64-Setup.zip` |
| Windows 11 ARM | `VodLabs-Recorder-Windows-arm64-Setup.zip` |
| macOS Apple Silicon | `VodLabs-Recorder-macOS-arm64.dmg` |
| macOS Intel | `VodLabs-Recorder-macOS-x64.dmg` |
| Linux x64 | `VodLabs-Recorder-Linux-x64-Setup.tar.gz` |

Wszystko w [Releases](https://github.com/vodlabs-io/recorder/releases/latest).
CLI na macOS/Linux: `curl -fsSL https://vodlabs.io/install.sh | sh`.

### 2. Serwer / NAS — Docker

```yaml
services:
  recorder:
    image: ghcr.io/vodlabs-io/recorder:latest
    container_name: vodlabs-recorder
    restart: unless-stopped
    user: "1000:1000"
    ports: ["8080:8080"]
    environment:
      TZ: Europe/Warsaw
    volumes:
      - ./config:/config
      - ./recordings:/recordings
      - cache:/cache
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    stop_grace_period: 2m
volumes:
  cache:
```

```bash
docker compose up -d
docker compose exec recorder vod web url
```

### 3. GitHub Actions — nagranie w chmurze

Workflow `.github/workflows/vodlabs-record.yml` (Actions → *VodLabs — nagranie
live (ręczne)* → *Run workflow*) pobiera oficjalne CLI, nagrywa podany stream
i publikuje plik jako artefakt do pobrania z strony uruchomienia.

- limit runnera: 6 h, artefakt trzymany 7 dni,
- nagrywaj tylko materiał, do którego masz prawa,
- w **publicznym** repo artefakt może pobrać każdy — dla prywatnych nagrań
  zrób prywatny fork albo usuń artefakt po pobraniu.

## Podstawowe komendy

```bash
vod record https://www.tiktok.com/@user/live     # dodaj kanał i nagrywaj, gdy wyjdzie live
vod record --once --duration 10m <url>           # jednorazowo, max 10 minut
vod streamer list
vod status
vod web url
vod quit
```
