"use client";

import { useEffect, useMemo, useState } from "react";
import { CampusMap } from "@/components/campus/CampusMap";
import { VoxuIntro } from "@/components/campus/VoxuIntro";
import {
  BriefView,
  EventFeed,
  HeadlineStats,
  IndicatorBars,
  Panel,
  StudentCard,
  ULTRA,
  VIOLET,
} from "@/components/campus/CampusPanels";
import { campusApi } from "@/lib/campusApi";
import type {
  CampusMapData,
  CampusPreset,
  CampusRun,
  ScenarioPreset,
  StudentAgent,
} from "@/types/campus";

const WEEK_MS = 2800;
const BUBBLE_MS = 1400;
const PHASE_LABEL = {
  announcement: "Announcement",
  adjustment: "Adjustment",
  settling: "Settling",
} as const;

type Mode = "preset" | "custom";

export default function CampusPage() {
  const [map, setMap] = useState<CampusMapData | null>(null);
  const [scenarios, setScenarios] = useState<ScenarioPreset[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [mode, setMode] = useState<Mode>("preset");
  const [campuses, setCampuses] = useState<CampusPreset[]>([]);
  const [campusId, setCampusId] = useState("nyu_tandon");
  const [presetId, setPresetId] = useState("library-overnight-close");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [facilityId, setFacilityId] = useState("");
  const [count, setCount] = useState(30);
  const [seed, setSeed] = useState(42);

  const [run, setRun] = useState<CampusRun | null>(null);
  const [running, setRunning] = useState(false);
  const [runError, setRunError] = useState<string | null>(null);
  const [weekIdx, setWeekIdx] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [tick, setTick] = useState(0);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [briefOpen, setBriefOpen] = useState(false);
  const [showIntro, setShowIntro] = useState(true);

  useEffect(() => {
    try {
      if (window.sessionStorage.getItem("voxu-intro-seen")) setShowIntro(false);
    } catch {
      // storage unavailable: show the intro
    }
  }, []);

  useEffect(() => {
    campusApi
      .campuses()
      .then(setCampuses)
      .catch((error: Error) => setLoadError(error.message));
  }, []);

  useEffect(() => {
    let cancelled = false;
    setRun(null);
    setPlaying(false);
    setWeekIdx(0);
    setBriefOpen(false);
    setSelectedId(null);
    setFacilityId("");
    setRunError(null);
    Promise.all([campusApi.map(campusId), campusApi.scenarios(campusId)])
      .then(([m, s]) => {
        if (cancelled) return;
        setMap(m);
        setScenarios(s);
        setLoadError(null);
      })
      .catch((error: Error) => !cancelled && setLoadError(error.message));
    return () => {
      cancelled = true;
    };
  }, [campusId]);

  useEffect(() => {
    if (!playing || !run) return;
    const last = run.weeks.length;
    const id = window.setInterval(() => {
      setWeekIdx((w) => Math.min(w + 1, last));
    }, WEEK_MS);
    return () => window.clearInterval(id);
  }, [playing, run]);

  useEffect(() => {
    if (playing && run && weekIdx >= run.weeks.length) {
      setPlaying(false);
      setBriefOpen(true);
    }
  }, [playing, run, weekIdx]);

  useEffect(() => {
    const id = window.setInterval(() => setTick((t) => t + 1), BUBBLE_MS);
    return () => window.clearInterval(id);
  }, []);

  const studentsById = useMemo(
    () => new Map<string, StudentAgent>(run?.students.map((s) => [s.id, s]) ?? []),
    [run],
  );

  async function startRun() {
    setRunning(true);
    setRunError(null);
    setPlaying(false);
    setBriefOpen(false);
    setSelectedId(null);
    try {
      const decision =
        mode === "preset"
          ? { preset_id: presetId, ...(facilityId ? { facility_id: facilityId } : {}) }
          : {
              title: title.trim(),
              description: description.trim(),
              ...(facilityId ? { facility_id: facilityId } : {}),
            };
      const result = await campusApi.run({
        campus_id: campusId,
        decision,
        count,
        seed,
      });
      setRun(result);
      setMap(result.map);
      setWeekIdx(0);
      setTick(0);
      setPlaying(true);
    } catch (error) {
      setRunError((error as Error).message);
    } finally {
      setRunning(false);
    }
  }

  const week = run && weekIdx > 0 ? run.weeks[weekIdx - 1] : null;
  const snapshot = week?.campus ?? run?.baseline ?? null;
  const selected = selectedId ? studentsById.get(selectedId) ?? null : null;
  const selectedState = selected && week ? week.students[selected.id] : null;
  const lastLine = useMemo(() => {
    if (!run || !selectedId) return null;
    for (let i = weekIdx - 1; i >= 0; i--) {
      const hit = run.weeks[i].events.find(
        (e) => e.type === "chat" && e.student_id === selectedId,
      );
      if (hit) return hit.text;
    }
    return null;
  }, [run, selectedId, weekIdx]);
  const activePreset = scenarios.find((s) => s.id === presetId);
  const campus = campuses.find((c) => c.id === campusId);
  const canRun =
    !running && (mode === "preset" ? Boolean(presetId) : title.trim().length > 3);
  const facilityForMap =
    run?.decision.facility_id ??
    (facilityId || (mode === "preset" ? activePreset?.facility_id ?? null : null));

  return (
    <div className="flex min-h-screen flex-col bg-[#f3eef8] text-[#2a0845]">
      {showIntro && <VoxuIntro onDone={() => setShowIntro(false)} />}
      <header
        className="flex items-center justify-between gap-4 px-5 py-3 text-white shadow-[0_3px_0_#2a0845]"
        style={{ background: VIOLET }}
      >
        <div className="flex items-center gap-3">
          <div className="grid h-9 place-items-center bg-white px-2 font-sans text-lg font-black tracking-tight text-[#57068c]">
            VoxU
          </div>
          <div>
            <div className="font-pixel text-[11px] tracking-widest">
              VOXU · VOICE OF NYU{campus ? ` · ${campus.name.toUpperCase()}` : ""}
            </div>
            <div className="text-[11px] text-[#e3d1f2]">
              {campus?.tagline ??
                "Try a campus decision on a simulated student body before real students live with it."}
            </div>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setShowIntro(true)}
          className="rounded border border-white/30 px-2 py-1 text-[11px] text-white/85 hover:bg-white/10"
          title="Replay the VoxU intro"
        >
          ▶ Intro
        </button>
        <nav
          className="flex flex-wrap items-center gap-1 rounded bg-white/10 p-1 text-[11px]"
          aria-label="Choose a campus"
        >
          {campuses.map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => setCampusId(c.id)}
              aria-pressed={c.id === campusId}
              title={c.tagline}
              className="rounded-sm px-2.5 py-1 font-semibold transition-colors"
              style={
                c.id === campusId
                  ? { background: "white", color: VIOLET }
                  : { color: "white" }
              }
            >
              {c.name}
            </button>
          ))}
        </nav>
        </div>
      </header>

      <main className="grid flex-1 grid-cols-1 gap-4 p-4 xl:grid-cols-[320px_minmax(0,1fr)_330px]">
        {/* ── Decision composer ───────────────────────────── */}
        <div className="space-y-4">
          <Panel title="1 · Propose a decision">
            <div className="mb-3 grid grid-cols-2 gap-1 rounded bg-[#eee6f3] p-1 text-[11px]">
              {(["preset", "custom"] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setMode(m)}
                  className="rounded-sm py-1 font-semibold transition-colors"
                  style={
                    mode === m
                      ? { background: VIOLET, color: "white" }
                      : { color: VIOLET }
                  }
                >
                  {m === "preset" ? "Example decisions" : "Write your own"}
                </button>
              ))}
            </div>

            {mode === "preset" ? (
              <div className="max-h-[300px] space-y-1.5 overflow-y-auto pr-1">
                {scenarios.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => {
                      setPresetId(s.id);
                      setFacilityId("");
                    }}
                    className="block w-full rounded border-2 px-2 py-1.5 text-left text-[12px] leading-snug transition-colors"
                    style={{
                      borderColor: presetId === s.id ? ULTRA : "#e3d6ef",
                      background: presetId === s.id ? "#f7f0fd" : "white",
                    }}
                  >
                    <div className="font-semibold">{s.title}</div>
                    {presetId === s.id && (
                      <div className="mt-0.5 text-[11px] text-[#7a6a90]">
                        {s.objective}
                      </div>
                    )}
                  </button>
                ))}
              </div>
            ) : (
              <div className="space-y-2 text-[12px]">
                <label className="block">
                  <span className="text-[11px] text-[#7a6a90]">Decision</span>
                  <input
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    maxLength={160}
                    placeholder="e.g. Close the dining hall on Sundays"
                    className="mt-0.5 w-full rounded border-2 border-[#e3d6ef] px-2 py-1.5 outline-none focus:border-[#8900e1]"
                  />
                </label>
                <label className="block">
                  <span className="text-[11px] text-[#7a6a90]">Details (optional)</span>
                  <textarea
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={3}
                    maxLength={2000}
                    placeholder="What changes, for whom, from when?"
                    className="mt-0.5 w-full resize-none rounded border-2 border-[#e3d6ef] px-2 py-1.5 outline-none focus:border-[#8900e1]"
                  />
                </label>
              </div>
            )}

            <div className="mt-3 grid grid-cols-2 gap-2 text-[11px]">
              <label className="col-span-2 block">
                <span className="text-[#7a6a90]">Facility affected</span>
                <select
                  value={facilityId}
                  onChange={(e) => setFacilityId(e.target.value)}
                  className="mt-0.5 w-full rounded border-2 border-[#e3d6ef] bg-white px-1.5 py-1"
                >
                  <option value="">
                    {mode === "preset" ? "Preset default" : "Detect from text"}
                  </option>
                  {map?.locations.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.name}
                    </option>
                  ))}
                </select>
              </label>
              <label className="block">
                <span className="text-[#7a6a90]">Students: {count}</span>
                <input
                  type="range"
                  min={10}
                  max={50}
                  value={count}
                  onChange={(e) => setCount(Number(e.target.value))}
                  className="w-full accent-[#8900e1]"
                />
              </label>
              <label className="block">
                <span className="text-[#7a6a90]">Seed</span>
                <input
                  type="number"
                  min={0}
                  value={seed}
                  onChange={(e) => setSeed(Math.max(0, Number(e.target.value) || 0))}
                  className="w-full rounded border-2 border-[#e3d6ef] px-1.5 py-0.5"
                />
              </label>
            </div>

            <button
              type="button"
              disabled={!canRun}
              onClick={startRun}
              className="mt-3 w-full rounded py-2 font-pixel text-[9px] uppercase tracking-widest text-white shadow-[2px_2px_0_#2a0845] transition-transform active:translate-y-px disabled:opacity-40"
              style={{ background: ULTRA }}
            >
              {running ? "Simulating…" : "▶ Run the semester"}
            </button>
            {runError && (
              <p className="mt-2 text-[11px] text-[#b0182f]">{runError}</p>
            )}
          </Panel>

          {selected && (
            <Panel title="Student">
              <StudentCard
                student={selected}
                state={selectedState}
                lastLine={lastLine}
                onClose={() => setSelectedId(null)}
              />
            </Panel>
          )}
        </div>

        {/* ── Map + timeline ──────────────────────────────── */}
        <div className="flex min-w-0 flex-col gap-3">
          <div
            className="relative overflow-hidden rounded-md border-2 bg-white shadow-[3px_3px_0_#2a0845]"
            style={{ borderColor: VIOLET }}
          >
            {map ? (
              <CampusMap
                map={map}
                students={run?.students ?? []}
                states={week?.students ?? null}
                homes={run?.homes ?? {}}
                events={week?.events ?? []}
                facilityId={facilityForMap}
                protesting={week?.campus.protesting ?? 0}
                bubbleTick={tick}
                selectedId={selectedId}
                onSelect={setSelectedId}
              />
            ) : (
              <div className="grid aspect-[56/36] place-items-center p-6 text-center text-[12px]">
                {loadError ? (
                  <div>
                    <p className="font-semibold text-[#b0182f]">
                      Can't reach the simulation backend ({loadError}).
                    </p>
                    <p className="mt-1 text-[#7a6a90]">
                      Start it with <code>cd backend &amp;&amp; uv run uvicorn main:app --port 8000</code>
                    </p>
                  </div>
                ) : (
                  <span className="animate-pulse font-pixel text-[9px] uppercase tracking-widest text-[#8a5cb8]">
                    Loading campus…
                  </span>
                )}
              </div>
            )}
            {!run && map && (
              <div className="pointer-events-none absolute inset-x-0 bottom-3 mx-auto w-fit rounded bg-[#2a0845]/85 px-3 py-1.5 text-[11px] text-white">
                Pick a decision and run the semester to populate campus.
              </div>
            )}
          </div>

          <div
            className="rounded-md border-2 bg-white px-3 py-2 shadow-[3px_3px_0_#2a0845]"
            style={{ borderColor: VIOLET }}
          >
            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                disabled={!run}
                onClick={() => {
                  if (run && weekIdx >= run.weeks.length) setWeekIdx(0);
                  setPlaying((p) => !p);
                }}
                className="rounded px-3 py-1 font-pixel text-[8px] uppercase text-white disabled:opacity-40"
                style={{ background: VIOLET }}
              >
                {playing ? "❚❚ Pause" : "▶ Play"}
              </button>
              <div className="font-pixel text-[9px] uppercase tracking-widest">
                {week ? `Week ${week.week}` : "Before"}
                {week && (
                  <span className="ml-2 rounded-sm bg-[#eee6f3] px-1.5 py-0.5 text-[7px] text-[#57068c]">
                    {PHASE_LABEL[week.phase]}
                  </span>
                )}
              </div>
              <input
                type="range"
                min={0}
                max={run?.weeks.length ?? 12}
                value={weekIdx}
                disabled={!run}
                onChange={(e) => {
                  setPlaying(false);
                  setWeekIdx(Number(e.target.value));
                }}
                className="min-w-[160px] flex-1 accent-[#8900e1]"
                aria-label="Semester week"
              />
              <button
                type="button"
                disabled={!run}
                onClick={() => setBriefOpen(true)}
                className="rounded border-2 px-2 py-1 font-pixel text-[8px] uppercase disabled:opacity-40"
                style={{ borderColor: ULTRA, color: ULTRA }}
              >
                Decision brief
              </button>
            </div>
            <p className="mt-1.5 min-h-[18px] text-[12px]">
              {week?.headline ??
                (run
                  ? `“${run.decision.title}” is announced. ${run.students.length} ${run.campus.name} students are about to find out.`
                  : "")}
            </p>
          </div>
        </div>

        {/* ── Campus pulse + feed ────────────────────────── */}
        <div className="space-y-4">
          <Panel title="2 · Campus pulse">
            {run && snapshot ? (
              <div className="space-y-3">
                <HeadlineStats
                  snapshot={snapshot}
                  baseline={run.baseline}
                  total={run.students.length}
                />
                <IndicatorBars
                  current={snapshot.indicators}
                  baseline={run.baseline.indicators}
                />
                <p className="text-[10px] text-[#7a6a90]">
                  Campus averages (0–100). Marker = before the decision.
                </p>
              </div>
            ) : (
              <p className="text-[11px] text-[#7a6a90]">
                Six indicators per student: financial stress, academic risk,
                wellbeing, belonging, trust in admin and intent to leave. They
                roll up into a campus wellbeing index.
              </p>
            )}
          </Panel>
          <Panel
            title="3 · This week on campus"
            right={week ? <span>{week.events.length} events</span> : null}
          >
            <div className="max-h-[360px] overflow-y-auto pr-1">
              <EventFeed
                events={week?.events ?? []}
                students={studentsById}
                onSelect={setSelectedId}
              />
            </div>
          </Panel>
        </div>
      </main>

      <footer className="px-5 pb-4 text-[10px] text-[#7a6a90]">
        Fictional students and an illustrative, stylised campus map. Not
        affiliated with or endorsed by NYU. A foresight aid, not a prediction.
      </footer>

      {briefOpen && run && (
        <div
          className="fixed inset-0 z-50 grid place-items-center bg-[#2a0845]/60 p-4"
          onClick={() => setBriefOpen(false)}
          onKeyDown={(e) => e.key === "Escape" && setBriefOpen(false)}
          role="presentation"
        >
          <div
            className="max-h-[90vh] w-full max-w-2xl overflow-y-auto"
            onClick={(e) => e.stopPropagation()}
            onKeyDown={(e) => e.stopPropagation()}
            role="dialog"
            aria-modal="true"
            aria-label="Decision brief"
          >
            <Panel
              title="Decision brief · end of semester"
              right={
                <button type="button" onClick={() => setBriefOpen(false)} aria-label="Close">
                  ✕
                </button>
              }
            >
              <BriefView run={run} />
            </Panel>
          </div>
        </div>
      )}
    </div>
  );
}
