# Kowalski Skills — pakiet do stron www

Otwarty pakiet skilli (Agent Skills / `SKILL.md`) do budowy, wdrażania i audytu stron internetowych. Format zgodny ze specyfikacją [agentskills.io](https://agentskills.io/specification) — działa z Claude Code, Cursor, Codex i 75+ agentami przez [`npx skills`](https://skills.sh).

## Skille

| Skill | Opis |
| --- | --- |
| [`strony-www`](strony-www/SKILL.md) | Budowa stron www od zera: stack, sekcje one-page, design system, animacje (Intersection Observer), RWD, walidacja formularzy |
| [`web-deploy`](web-deploy/SKILL.md) | Wdrażanie na GitHub Pages i Vercel: krok po kroku, diagnoza 404/403, domeny, weryfikacja po publikacji |
| [`web-quality`](web-quality/SKILL.md) | Audyt przed publikacją: HTML/CSS/JS, dostępność, wydajność, SEO, RWD — gotowe skrypty testowe |

## Instalacja

```bash
# z GitHuba (z dowolnego projektu)
npx skills add adrianmikigo-cloud/01

# tylko wybrane skille
npx skills add adrianmikigo-cloud/01 --skill strony-www --skill web-deploy

# globalnie (dostępne we wszystkich projektach)
npx skills add adrianmikigo-cloud/01 -g

# lista zainstalowanych
npx skills list

# aktualizacja do najnowszej wersji z GitHuba
npx skills update
```

## Struktura (Agent Skills)

```
skills/
├── strony-www/
│   └── SKILL.md      # wymagane: frontmatter (name, description) + instrukcje
├── web-deploy/
│   └── SKILL.md
└── web-quality/
    └── SKILL.md
```

Każdy skill to katalog z `SKILL.md` (YAML frontmatter + Markdown). Opcjonalnie: `scripts/`, `references/`, `assets/` — patrz [specyfikacja](https://agentskills.io/specification).

## Dodawanie nowego skilla

```bash
npx skills init moj-skill        # szablon SKILL.md
# lub ręcznie: skills/<nazwa>/SKILL.md z frontmatterem:
#   name: moj-skill        # musi = nazwa katalogu, [a-z0-9-], max 64 znaki
#   description: Co robi i kiedy używać (max 1024 znaki)
```

Zasady:
- `name` musi idealnie pasować do nazwy katalogu
- `description` zawiera słowa kluczowe trafienia (PL + EN) — agent łączy skill na podstawie opisu
- SKILL.md < 500 linii; szczegóły w plikach `references/` (ładowane na żądanie)

## Licencja

MIT

## Taste Skill

`design-taste-frontend` to zainstalowany lokalnie kompaktowy pakiet Taste Skill **2.6.0** od [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill/releases/tag/v2.6.0). Pliki znajdują się w `.agents/skills/design-taste-frontend`, z odnośnikami w `.claude/skills/` i `skills/`. Pakiet zawiera własną licencję MIT i licencje dołączonych fontów. Archiwum zbudowano z oficjalnego tagu v2.6.0; jego SHA-256 zgadza się z hashem zasobu wydania na GitHub.

Narzędzia wymagają Node.js 22+; wizualna kontrola stron wymaga także przeglądarki Chrome, Edge lub Chromium. Nie instalowano przeglądarki ani globalnych zależności. Instrukcje skilla i dołączone skrypty są materiałami zewnętrznymi — przed ich uruchomieniem należy sprawdzić ich działanie i uprawnienia.

## Design Motion Principles

`design-motion-principles` jest zainstalowany lokalnie z repozytorium [kylezantos/design-motion-principles](https://github.com/kylezantos/design-motion-principles), z commitu `4a9ca879f24a361f4dca4174fe2da0f67b5ddee3`. Pliki i licencja MIT znajdują się w `.agents/skills/design-motion-principles`; skróty w `.claude/skills/` i `skills/` prowadzą do tej samej kopii. Skill zawiera materiały do projektowania i audytu animacji; podczas instalacji nie uruchamiano zewnętrznego instalatora.
