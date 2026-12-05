# Simulacra NYU — Frontend

Next.js 16 (App Router, React 19, React Compiler) + Tailwind CSS v4, linted with Biome.

```bash
bun install
bun dev        # http://localhost:3000 (redirects to /campus)
bun run build
bun lint
```

Set `NEXT_PUBLIC_API_URL` if the backend is not on `http://localhost:8000`.

- `src/app/campus/page.tsx` — the simulator: campus switcher, decision composer, playback, brief
- `src/components/campus/CampusMap.tsx` — SVG campus map with walking students, chat bubbles and rallies
- `src/components/campus/CampusPanels.tsx` — indicators, event feed, student card, decision brief
- `src/lib/campusApi.ts`, `src/types/campus.ts` — API client and types mirroring the backend
