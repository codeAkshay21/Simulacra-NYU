"use client";

import {
  type CampusEvent,
  type CampusRun,
  type CampusSnapshot,
  type EquityGroup,
  type EventType,
  GROUP_LABEL,
  HIGHER_IS_WORSE,
  INDICATOR_LABEL,
  INDICATORS,
  type Indicator,
  type Indicators,
  type StudentAgent,
  type StudentState,
} from "@/types/campus";
import { MOOD_COLOR } from "./CampusMap";

export const VIOLET = "#57068c";
export const ULTRA = "#8900e1";

export function Panel({
  title,
  children,
  className = "",
  right,
}: {
  title: string;
  children: React.ReactNode;
  className?: string;
  right?: React.ReactNode;
}) {
  return (
    <section
      className={`rounded-md border-2 bg-white shadow-[3px_3px_0_#2a0845] ${className}`}
      style={{ borderColor: VIOLET }}
    >
      <header
        className="flex items-center justify-between px-3 py-1.5 font-pixel text-[8px] uppercase tracking-widest text-white"
        style={{ background: VIOLET }}
      >
        <span>{title}</span>
        {right}
      </header>
      <div className="p-3">{children}</div>
    </section>
  );
}

function harmOf(indicator: Indicator, delta: number): number {
  return HIGHER_IS_WORSE.has(indicator) ? delta : -delta;
}

export function IndicatorBars({
  current,
  baseline,
}: {
  current: Indicators;
  baseline: Indicators;
}) {
  return (
    <div className="space-y-2">
      {INDICATORS.map((indicator) => {
        const value = current[indicator];
        const delta = value - baseline[indicator];
        const harm = harmOf(indicator, delta);
        const tone =
          Math.abs(delta) < 0.005
            ? "text-neutral-400"
            : harm > 0
              ? "text-[#b0182f]"
              : "text-[#2f9e6b]";
        return (
          <div key={indicator}>
            <div className="flex justify-between text-[11px] text-[#2a0845]">
              <span>{INDICATOR_LABEL[indicator]}</span>
              <span className="tabular-nums">
                {(value * 100).toFixed(0)}
                <span className={`ml-1.5 ${tone}`}>
                  {delta >= 0 ? "+" : ""}
                  {(delta * 100).toFixed(1)}
                </span>
              </span>
            </div>
            <div className="relative mt-0.5 h-2 overflow-hidden rounded-sm bg-[#eee6f3]">
              <div
                className="absolute inset-y-0 left-0 transition-[width] duration-700"
                style={{
                  width: `${value * 100}%`,
                  background: HIGHER_IS_WORSE.has(indicator) ? "#c66" : ULTRA,
                }}
              />
              <div
                className="absolute inset-y-0 w-0.5 bg-[#2a0845]"
                style={{ left: `${baseline[indicator] * 100}%` }}
                title="Before the decision"
              />
            </div>
          </div>
        );
      })}
    </div>
  );
}

export function HeadlineStats({
  snapshot,
  baseline,
  total,
}: {
  snapshot: CampusSnapshot;
  baseline: CampusSnapshot;
  total: number;
}) {
  const cwiDelta = snapshot.cwi - baseline.cwi;
  const stancePct = ((snapshot.stance + 1) / 2) * 100;
  return (
    <div className="grid grid-cols-3 gap-2 text-center">
      <Stat
        label="Wellbeing idx"
        value={(snapshot.cwi * 100).toFixed(1)}
        sub={`${cwiDelta >= 0 ? "+" : ""}${(cwiDelta * 100).toFixed(1)}`}
        tone={cwiDelta < -0.001 ? "bad" : cwiDelta > 0.001 ? "good" : "flat"}
      />
      <Stat
        label="Heard of it"
        value={`${snapshot.aware}/${total}`}
        sub={`${Math.round((snapshot.aware / total) * 100)}%`}
        tone="flat"
      />
      <Stat
        label="Rallying"
        value={String(snapshot.protesting)}
        sub={snapshot.protesting >= 3 ? "on Commons" : "quiet"}
        tone={snapshot.protesting >= 3 ? "bad" : "flat"}
      />
      <div className="col-span-3 mt-1">
        <div className="flex justify-between text-[10px] text-[#2a0845]">
          <span>Oppose</span>
          <span className="font-pixel text-[7px] uppercase">Stance</span>
          <span>Support</span>
        </div>
        <div className="relative mt-1 h-3 rounded-sm bg-gradient-to-r from-[#e0533d] via-[#eee6f3] to-[#2f9e6b]">
          <div
            className="absolute -top-0.5 h-4 w-1.5 -translate-x-1/2 rounded-sm bg-[#2a0845] transition-[left] duration-700"
            style={{ left: `${stancePct}%` }}
          />
        </div>
      </div>
    </div>
  );
}

function Stat({
  label,
  value,
  sub,
  tone,
}: {
  label: string;
  value: string;
  sub: string;
  tone: "good" | "bad" | "flat";
}) {
  const color =
    tone === "bad" ? "#b0182f" : tone === "good" ? "#2f9e6b" : "#7a6a90";
  return (
    <div className="rounded border border-[#d9c8ea] bg-[#f7f2fb] px-1 py-1.5">
      <div className="font-pixel text-[6.5px] uppercase tracking-wider text-[#7a6a90]">
        {label}
      </div>
      <div className="mt-1 text-base font-bold tabular-nums text-[#2a0845]">
        {value}
      </div>
      <div className="text-[10px] tabular-nums" style={{ color }}>
        {sub}
      </div>
    </div>
  );
}

const EVENT_BADGE: Record<EventType, { label: string; color: string }> = {
  move: { label: "routine", color: "#9b8bb0" },
  chat: { label: "chat", color: "#57068c" },
  protest: { label: "rally", color: "#b0182f" },
  seek_help: { label: "help", color: "#2d5ea8" },
  adjust_finances: { label: "money", color: "#1f7a72" },
  academic_change: { label: "academic", color: "#c4602a" },
  organise: { label: "organise", color: "#8900e1" },
  publish: { label: "press", color: "#2a0845" },
  admin_response: { label: "admin", color: "#9a6a1c" },
};

export function EventFeed({
  events,
  students,
  onSelect,
}: {
  events: CampusEvent[];
  students: Map<string, StudentAgent>;
  onSelect: (id: string) => void;
}) {
  const priority: EventType[] = [
    "publish",
    "admin_response",
    "protest",
    "organise",
    "seek_help",
    "adjust_finances",
    "academic_change",
    "chat",
    "move",
  ];
  const sorted = [...events].sort(
    (a, b) => priority.indexOf(a.type) - priority.indexOf(b.type),
  );
  if (!sorted.length)
    return (
      <p className="text-[11px] text-neutral-500">
        Pick a decision and press run to see how students react.
      </p>
    );
  return (
    <ul className="space-y-1.5">
      {sorted.map((event, i) => {
        const badge = EVENT_BADGE[event.type];
        const student = event.student_id
          ? students.get(event.student_id)
          : undefined;
        return (
          <li
            key={`${event.type}-${event.student_id}-${i}`}
            className="text-[11px] leading-snug text-[#2a0845]"
          >
            <span
              className="mr-1.5 inline-block rounded-sm px-1 py-px font-pixel text-[6.5px] uppercase text-white"
              style={{ background: badge.color }}
            >
              {badge.label}
            </span>
            {student && event.type === "chat" ? (
              <>
                <button
                  type="button"
                  className="font-semibold underline decoration-dotted"
                  onClick={() => onSelect(student.id)}
                >
                  {student.name.split(" ")[0]}
                </button>
                : “{event.text}”
              </>
            ) : (
              event.text
            )}
          </li>
        );
      })}
    </ul>
  );
}

function groupsOf(student: StudentAgent): EquityGroup[] {
  const groups: EquityGroup[] = [];
  if (student.income_band === "low") groups.push("low_income");
  if (student.first_gen) groups.push("first_gen");
  if (student.international) groups.push("international");
  if (student.commuter) groups.push("commuter");
  if (student.disability_registered) groups.push("disability_registered");
  if (student.works_hours_per_week >= 15) groups.push("working_student");
  if (student.caregiver) groups.push("caregiver");
  if (student.student_athlete) groups.push("student_athlete");
  if (student.housing === "nyu_residence") groups.push("campus_resident");
  return groups;
}

const HOUSING_LABEL = {
  nyu_residence: "Lives in Othmer Hall",
  off_campus_shared: "Shared apartment off campus",
  family_home: "Commutes from family home",
} as const;

export function StudentCard({
  student,
  state,
  lastLine,
  onClose,
}: {
  student: StudentAgent;
  state: StudentState | null;
  lastLine: string | null;
  onClose: () => void;
}) {
  const indicators = state?.indicators ?? student.indicators;
  return (
    <div>
      <div className="flex items-start justify-between">
        <div>
          <div className="text-sm font-bold text-[#2a0845]">{student.name}</div>
          <div className="text-[11px] text-[#7a6a90]">
            {student.school} · {student.year.replace("_", " ")} ·{" "}
            {HOUSING_LABEL[student.housing]}
            {student.works_hours_per_week > 0 &&
              ` · works ${student.works_hours_per_week}h/wk`}
          </div>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="text-xs text-[#7a6a90] hover:text-[#2a0845]"
          aria-label="Close student card"
        >
          ✕
        </button>
      </div>
      <div className="mt-2 flex flex-wrap gap-1">
        {groupsOf(student).map((g) => (
          <span
            key={g}
            className="rounded-sm bg-[#eee6f3] px-1.5 py-0.5 text-[10px] text-[#57068c]"
          >
            {GROUP_LABEL[g]}
          </span>
        ))}
      </div>
      {state && (
        <div className="mt-2 flex items-center gap-2 text-[11px] text-[#2a0845]">
          <span
            className="inline-block h-3 w-3 rounded-full"
            style={{ background: MOOD_COLOR[state.mood] }}
          />
          <span className="capitalize">{state.mood}</span>
          <span className="text-[#7a6a90]">
            · stance {state.stance >= 0 ? "+" : ""}
            {state.stance.toFixed(2)}
            {!state.aware && " · hasn't heard yet"}
          </span>
        </div>
      )}
      {lastLine && (
        <p className="mt-2 rounded border-l-4 border-[#8900e1] bg-[#f7f2fb] px-2 py-1 text-[11px] italic text-[#2a0845]">
          “{lastLine}”
        </p>
      )}
      <div className="mt-2">
        <IndicatorBars current={indicators} baseline={student.indicators} />
      </div>
    </div>
  );
}

export function BriefView({ run }: { run: CampusRun }) {
  const { brief, report } = run;
  const evaluated = report.groups.filter((g) => g.status === "evaluated");
  const skipped = report.groups.filter(
    (g) => g.status === "insufficient_sample",
  );
  return (
    <div className="space-y-4 text-[#2a0845]">
      <p className="text-sm font-semibold leading-snug">{brief.headline}</p>
      <div className="grid grid-cols-3 gap-2 text-center text-[11px]">
        <div className="rounded bg-[#f7f2fb] p-2">
          <div className="text-lg font-bold">
            {brief.cwi_change >= 0 ? "+" : ""}
            {(brief.cwi_change * 100).toFixed(1)}
          </div>
          wellbeing index
        </div>
        <div className="rounded bg-[#fdecea] p-2">
          <div className="text-lg font-bold">
            {Math.round(brief.oppose_share * 100)}%
          </div>
          oppose
        </div>
        <div className="rounded bg-[#e8f6ee] p-2">
          <div className="text-lg font-bold">
            {Math.round(brief.support_share * 100)}%
          </div>
          support
        </div>
      </div>

      <div>
        <h4 className="mb-1 font-pixel text-[8px] uppercase tracking-widest text-[#57068c]">
          Equity breakdown · change vs campus average
        </h4>
        <div className="overflow-x-auto">
          <table className="w-full text-[11px] tabular-nums">
            <thead>
              <tr className="text-left text-[#7a6a90]">
                <th className="py-1 pr-2 font-normal">Group</th>
                <th className="px-1 font-normal">n</th>
                {INDICATORS.map((i) => (
                  <th key={i} className="px-1 font-normal">
                    {INDICATOR_LABEL[i].split(" ")[0]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {evaluated.map((g) => (
                <tr key={g.group} className="border-t border-[#eee6f3]">
                  <td className="py-1 pr-2">
                    {GROUP_LABEL[g.group]}
                    {g.flagged_indicators.length > 0 && (
                      <span className="ml-1 text-[#b0182f]" title="Disproportionate harm">
                        ⚑
                      </span>
                    )}
                  </td>
                  <td className="px-1">{g.n}</td>
                  {INDICATORS.map((i) => {
                    const gap = g.gap?.[i] ?? 0;
                    const harm = harmOf(i, gap);
                    const flagged = g.flagged_indicators.includes(i);
                    return (
                      <td
                        key={i}
                        className="px-1"
                        style={{
                          color:
                            harm > 0.02 ? "#b0182f" : harm < -0.02 ? "#2f9e6b" : "#7a6a90",
                          fontWeight: flagged ? 700 : 400,
                          background: flagged ? "#fdecea" : undefined,
                        }}
                      >
                        {gap >= 0 ? "+" : ""}
                        {(gap * 100).toFixed(0)}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {skipped.length > 0 && (
          <p className="mt-1 text-[10px] text-[#7a6a90]">
            Not shown (fewer than 3 students in this roster):{" "}
            {skipped.map((g) => GROUP_LABEL[g.group]).join(", ")}.
          </p>
        )}
      </div>

      {brief.objections.length > 0 && (
        <div>
          <h4 className="mb-1 font-pixel text-[8px] uppercase tracking-widest text-[#57068c]">
            What students are saying
          </h4>
          <ul className="space-y-1 text-[12px]">
            {brief.objections.map((o) => (
              <li key={o} className="border-l-4 border-[#e0533d] pl-2 italic">
                “{o}”
              </li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <h4 className="mb-1 font-pixel text-[8px] uppercase tracking-widest text-[#57068c]">
          Suggested mitigations
        </h4>
        <ul className="list-disc space-y-1 pl-5 text-[12px]">
          {brief.mitigations.map((m) => (
            <li key={m}>{m}</li>
          ))}
        </ul>
      </div>
      <p className="text-[10px] italic text-[#7a6a90]">{brief.caveat}</p>
    </div>
  );
}
