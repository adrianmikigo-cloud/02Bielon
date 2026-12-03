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
