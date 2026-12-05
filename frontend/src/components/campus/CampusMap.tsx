"use client";

import { useMemo } from "react";
import type {
  CampusEvent,
  CampusLocation,
  CampusMapData,
  EventType,
  Mood,
  StudentAgent,
  StudentState,
} from "@/types/campus";

const U = 20; // px per map grid unit
const AVATAR = 18;

export const MOOD_COLOR: Record<Mood, string> = {
  thriving: "#2f9e6b",
  content: "#7cb342",
  uneasy: "#e0b020",
  stressed: "#ef8a2b",
  upset: "#e0533d",
  furious: "#b0182f",
};

const KIND_STYLE: Record<
  CampusLocation["kind"],
  { fill: string; roof: string; icon: string }
> = {
  residence: { fill: "#e7dbf3", roof: "#8a5cb8", icon: "🛏" },
  academic: { fill: "#efe9f6", roof: "#57068c", icon: "🎓" },
  library: { fill: "#f6ecd6", roof: "#9a6a1c", icon: "📚" },
  dining: { fill: "#fbe4d3", roof: "#c4602a", icon: "🍽" },
  makerspace: { fill: "#dcf0ee", roof: "#1f7a72", icon: "🛠" },
  services: { fill: "#dde8f7", roof: "#2d5ea8", icon: "🩺" },
  green: { fill: "#bfe0a8", roof: "#5c9a3c", icon: "🌳" },
  transit: { fill: "#d9d9de", roof: "#2b2b33", icon: "🚇" },
  street: { fill: "#ddd", roof: "#999", icon: "" },
};

const EVENT_ICON: Partial<Record<EventType, string>> = {
  protest: "✊",
  seek_help: "🩺",
  adjust_finances: "💵",
  academic_change: "📉",
  organise: "📣",
};

function hash(text: string): number {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

/** Lay students out on a jittered grid inside the building they are in this week. */
function slotPositions(
  map: CampusMapData,
  placement: Record<string, string>,
): Record<string, { x: number; y: number }> {
  const byLocation = new Map<string, string[]>();
  for (const [sid, loc] of Object.entries(placement)) {
    const list = byLocation.get(loc) ?? [];
    list.push(sid);
    byLocation.set(loc, list);
  }
  const out: Record<string, { x: number; y: number }> = {};
  for (const loc of map.locations) {
    const ids = (byLocation.get(loc.id) ?? []).sort();
    if (!ids.length) continue;
    const pad = 10;
    const top = loc.kind === "green" ? 8 : 22;
    const width = loc.w * U - pad * 2;
    const height = loc.h * U - top - pad;
    const cols = Math.max(1, Math.floor(width / (AVATAR + 4)));
    const rows = Math.max(1, Math.ceil(ids.length / cols));
    const rowGap = Math.min(AVATAR + 4, height / rows);
    ids.forEach((sid, i) => {
      const col = i % cols;
      const row = Math.floor(i / cols);
      const jitter = (hash(sid + loc.id) % 5) - 2;
      out[sid] = {
        x: loc.x * U + pad + col * (AVATAR + 4) + AVATAR / 2 + jitter,
        y: loc.y * U + top + row * rowGap + AVATAR / 2 + 2,
      };
    });
  }
  return out;
}

/** Midpoint of the widest stretch of road not crossed by a perpendicular road. */
function labelSpot(
  crossings: number[][],
  length: number,
): number {
  const cuts = [[0, 0], ...crossings, [length, length]].sort((a, b) => a[0] - b[0]);
  let best = [0, length];
  for (let i = 0; i < cuts.length - 1; i++) {
    const start = cuts[i][1];
    const end = cuts[i + 1][0];
    if (end - start > best[1] - best[0]) best = [start, end];
  }
  return (best[0] + best[1]) / 2;
}

function Palm({ x, y }: { x: number; y: number }) {
  return (
    <g>
      <rect x={x - 1.5} y={y - 2} width="3" height="12" fill="#8a6a3c" />
      <path
        d={`M${x} ${y - 2} q-10 -2 -13 5 M${x} ${y - 2} q10 -2 13 5 M${x} ${y - 2} q-6 -9 -12 -8 M${x} ${y - 2} q6 -9 12 -8`}
        stroke="#3f8f4a"
        strokeWidth="3"
        fill="none"
        strokeLinecap="round"
      />
    </g>
  );
}

function initials(name: string): string {
  return name
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2);
}

function wrap(text: string, max = 34): string[] {
  const words = text.split(" ");
  const lines: string[] = [];
  let line = "";
  for (const word of words) {
    if ((line + word).length > max && line) {
      lines.push(line.trim());
      line = "";
    }
    line += `${word} `;
  }
  if (line.trim()) lines.push(line.trim());
  return lines.slice(0, 3);
}

interface Props {
  map: CampusMapData;
  students: StudentAgent[];
  states: Record<string, StudentState> | null;
  homes: Record<string, string>;
  events: CampusEvent[];
  facilityId: string | null;
  protesting: number;
  bubbleTick: number;
  selectedId: string | null;
  onSelect: (id: string | null) => void;
}

export function CampusMap({
  map,
  students,
  states,
  homes,
  events,
  facilityId,
  protesting,
  bubbleTick,
  selectedId,
  onSelect,
}: Props) {
  const placement = useMemo(() => {
    const out: Record<string, string> = {};
    for (const s of students) {
      out[s.id] = states?.[s.id]?.location_id ?? homes[s.id] ?? "";
    }
    return out;
  }, [students, states, homes]);
  const positions = useMemo(
    () => slotPositions(map, placement),
    [map, placement],
  );

  const chats = events.filter((e) => e.type === "chat" && e.student_id);
  const visibleChats =
    chats.length === 0
      ? []
      : [0, 1].map((k) => chats[(bubbleTick * 2 + k) % chats.length]);
  const uniqueChats = visibleChats.filter(
    (e, i, arr) => arr.findIndex((x) => x === e) === i,
  );
  const icons = new Map<string, string>();
  for (const e of events) {
    const icon = EVENT_ICON[e.type];
    if (icon && e.student_id) icons.set(e.student_id, icon);
  }
  const commons = map.locations.find((l) => l.role === "commons");
  const desert = map.theme === "desert";
  const verticalRoads = map.roads.filter((r) => r.h > r.w);
  const horizontalRoads = map.roads.filter((r) => r.w >= r.h);
  const hLabelX =
    labelSpot(verticalRoads.map((r) => [r.x, r.x + r.w]), map.width) * U;
  const vLabelY =
    labelSpot(horizontalRoads.map((r) => [r.y, r.y + r.h]), map.height) * U;
  if (states) {
    for (const [sid, st] of Object.entries(states)) {
      if (st.location_id === commons?.id && st.stance < -0.55 && protesting >= 3)
        icons.set(sid, "✊");
    }
  }
  const W = map.width * U;
  const H = map.height * U;

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      className="h-full w-full select-none"
      role="img"
      aria-label="Map of NYU Tandon around MetroTech Center"
      onClick={() => onSelect(null)}
      onKeyDown={(e) => e.key === "Escape" && onSelect(null)}
    >
      <defs>
        <pattern
          id="windows"
          width="10"
          height="9"
          patternUnits="userSpaceOnUse"
        >
          <rect x="2" y="2" width="5" height="4" fill="#57068c" opacity="0.12" />
        </pattern>
        <pattern id="pavers" width="14" height="14" patternUnits="userSpaceOnUse">
          <rect width="14" height="14" fill={desert ? "#efe0c0" : "#ebe7f0"} />
          <path d="M0 0H14M0 0V14" stroke={desert ? "#e3cfa6" : "#dcd5e6"} strokeWidth="1" />
        </pattern>
        <filter id="shadow" x="-10%" y="-10%" width="130%" height="130%">
          <feDropShadow dx="2" dy="3" stdDeviation="0" floodColor="#2a0845" floodOpacity="0.25" />
        </filter>
      </defs>

      <rect width={W} height={H} fill="url(#pavers)" />

      {map.roads.map((road) => {
        const horizontal = road.w > road.h;
        return (
          <g key={road.name}>
            <rect
              x={road.x * U}
              y={road.y * U}
              width={road.w * U}
              height={road.h * U}
              fill="#4a4458"
            />
            <line
              x1={horizontal ? road.x * U : (road.x + road.w / 2) * U}
              y1={horizontal ? (road.y + road.h / 2) * U : road.y * U}
              x2={horizontal ? (road.x + road.w) * U : (road.x + road.w / 2) * U}
              y2={horizontal ? (road.y + road.h / 2) * U : (road.y + road.h) * U}
              stroke="#f4d35e"
              strokeWidth="2"
              strokeDasharray="10 10"
            />
            <text
              x={horizontal ? hLabelX : (road.x + road.w / 2) * U}
              y={horizontal ? (road.y + road.h / 2) * U + 4 : vLabelY}
              fill="#fff"
              fontSize="11"
              fontFamily="var(--font-press-start-2p), monospace"
              textAnchor="middle"
              transform={
                horizontal
                  ? undefined
                  : `rotate(-90 ${(road.x + road.w / 2) * U} ${vLabelY})`
              }
              dy={horizontal ? 0 : 4}
            >
              {road.name.toUpperCase()}
            </text>
          </g>
        );
      })}

      {map.locations.map((loc) => {
        const style = KIND_STYLE[loc.kind];
        const x = loc.x * U;
        const y = loc.y * U;
        const w = loc.w * U;
        const h = loc.h * U;
        const isFacility = loc.id === facilityId;
        if (loc.kind === "green") {
          const highline = loc.landmark === "highline";
          const treeXs = highline
            ? [0.04, 0.14, 0.26, 0.38, 0.62, 0.74, 0.86, 0.96]
            : [0.08, 0.22, 0.38, 0.62, 0.78, 0.92];
          return (
            <g key={loc.id}>
              <title>{`${loc.name}: ${loc.blurb}`}</title>
              {highline && (
                <rect x={x + 3} y={y + 5} width={w} height={h} rx="6" fill="#2a0845" opacity="0.18" />
              )}
              <rect
                x={x}
                y={y}
                width={w}
                height={h}
                rx="6"
                fill={highline ? "#cfe5b4" : style.fill}
                stroke={highline ? "#b99b62" : "#7fb05a"}
                strokeWidth={highline ? 4 : 2}
              />
              <path
                d={
                  highline
                    ? `M${x} ${y + h / 2} H${x + w}`
                    : `M${x} ${y + h / 2} H${x + w} M${x + w / 2} ${y} V${y + h}`
                }
                stroke={highline ? "#e9dcc0" : "#e8e0c8"}
                strokeWidth={highline ? 14 : 10}
              />
              {loc.landmark !== "highline" && (
                <>
                  <circle cx={x + w / 2} cy={y + h / 2} r="18" fill="#e8e0c8" />
                  <circle cx={x + w / 2} cy={y + h / 2} r="9" fill="#7ec8e3" />
                </>
              )}
              {loc.landmark === "arch" && (
                <g transform={`translate(${x + w / 2}, ${y + 14})`}>
                  <rect x="-22" y="-10" width="44" height="34" fill="#f4efe6" stroke="#8a7d6a" strokeWidth="1.5" />
                  <path d="M-11 24 V6 A11 11 0 0 1 11 6 V24 Z" fill="#cfe5b4" stroke="#8a7d6a" strokeWidth="1.5" />
                  <rect x="-24" y="-13" width="48" height="5" fill="#e6dfd2" stroke="#8a7d6a" strokeWidth="1" />
                </g>
              )}
              {treeXs.map((fx, i) => {
                const ty = y + (i % 2 ? h * 0.2 : h * 0.82);
                return desert ? (
                  <Palm key={fx} x={x + w * fx} y={ty} />
                ) : (
                  <g key={fx}>
                    <circle cx={x + w * fx} cy={ty} r="9" fill="#4f8f34" />
                    <circle cx={x + w * fx - 3} cy={ty - 3} r="4" fill="#6fb04a" />
                  </g>
                );
              })}
              <text
                x={x + 8}
                y={y + 16}
                fontSize="10"
                fill="#2f5a1c"
                fontFamily="var(--font-press-start-2p), monospace"
              >
                {loc.short.toUpperCase()}
              </text>
              {isFacility && <FacilityOutline x={x} y={y} w={w} h={h} />}
            </g>
          );
        }
        return (
          <g key={loc.id} filter="url(#shadow)">
            <title>{`${loc.name}: ${loc.blurb}`}</title>
            <rect x={x} y={y} width={w} height={h} fill={style.fill} stroke={style.roof} strokeWidth="2" />
            <rect x={x} y={y} width={w} height={h} fill="url(#windows)" />
            <rect x={x} y={y} width={w} height={16} fill={style.roof} />
            <text
              x={x + 6}
              y={y + 12}
              fontSize="9"
              fill="#fff"
              fontFamily="var(--font-press-start-2p), monospace"
            >
              {style.icon} {loc.short.toUpperCase()}
            </text>
            {isFacility && <FacilityOutline x={x} y={y} w={w} h={h} />}
          </g>
        );
      })}

      {commons && protesting >= 3 && (
        <g>
          <circle
            cx={(commons.x + commons.w / 2) * U}
            cy={(commons.y + commons.h / 2) * U}
            r={40 + protesting * 3}
            fill="#b0182f"
            opacity="0.12"
          >
            <animate attributeName="r" values={`${40 + protesting * 3};${52 + protesting * 3};${40 + protesting * 3}`} dur="1.6s" repeatCount="indefinite" />
          </circle>
          <text
            x={(commons.x + commons.w / 2) * U}
            y={commons.y * U - 4}
            textAnchor="middle"
            fontSize="10"
            fill="#b0182f"
            fontFamily="var(--font-press-start-2p), monospace"
          >
            ✊ RALLY · {protesting}
          </text>
        </g>
      )}

      {students.map((s) => {
        const pos = positions[s.id];
        if (!pos) return null;
        const state = states?.[s.id];
        const color = state ? MOOD_COLOR[state.mood] : "#9b8bb0";
        const selected = s.id === selectedId;
        const icon = icons.get(s.id);
        return (
          <g
            key={s.id}
            style={{
              transform: `translate(${pos.x}px, ${pos.y}px)`,
              transition: "transform 1.1s cubic-bezier(.45,.05,.35,1)",
              cursor: "pointer",
            }}
            onClick={(e) => {
              e.stopPropagation();
              onSelect(s.id);
            }}
          >
            <title>{s.name}</title>
            {state?.aware && (
              <circle r={AVATAR / 2 + 2.5} fill="none" stroke="#8900e1" strokeWidth="1.5" opacity="0.7" />
            )}
            {selected && (
              <circle r={AVATAR / 2 + 5} fill="none" stroke="#57068c" strokeWidth="2.5">
                <animate attributeName="r" values={`${AVATAR / 2 + 4};${AVATAR / 2 + 7};${AVATAR / 2 + 4}`} dur="1s" repeatCount="indefinite" />
              </circle>
            )}
            <circle r={AVATAR / 2} fill={color} stroke="#2a0845" strokeWidth="1.2" />
            <text
              textAnchor="middle"
              dy="3"
              fontSize="7.5"
              fill="#fff"
              fontWeight="700"
              fontFamily="var(--font-geist-mono), monospace"
            >
              {initials(s.name)}
            </text>
            {icon && (
              <text x="6" y="-7" fontSize="10">
                {icon}
              </text>
            )}
          </g>
        );
      })}

      {uniqueChats.map((event) => {
        const pos = event.student_id ? positions[event.student_id] : undefined;
        if (!pos) return null;
        const lines = wrap(event.text);
        const bw = Math.max(...lines.map((l) => l.length)) * 5.6 + 14;
        const bh = lines.length * 11 + 10;
        const bx = Math.min(Math.max(pos.x - bw / 2, 4), W - bw - 4);
        const by = Math.max(pos.y - AVATAR - bh, 4);
        return (
          <g key={`${event.student_id}-${event.text}`} className="campus-bubble">
            <rect x={bx} y={by} width={bw} height={bh} rx="4" fill="#fff" stroke="#57068c" strokeWidth="1.5" />
            <path d={`M${pos.x - 4} ${by + bh} L${pos.x} ${by + bh + 6} L${pos.x + 4} ${by + bh}`} fill="#fff" stroke="#57068c" strokeWidth="1.5" />
            {lines.map((line, i) => (
              <text
                key={line}
                x={bx + 7}
                y={by + 14 + i * 11}
                fontSize="9.5"
                fill="#2a0845"
                fontFamily="var(--font-geist-mono), monospace"
              >
                {line}
              </text>
            ))}
          </g>
        );
      })}
    </svg>
  );
}

function FacilityOutline({ x, y, w, h }: { x: number; y: number; w: number; h: number }) {
  return (
    <g>
      <rect
        x={x - 5}
        y={y - 5}
        width={w + 10}
        height={h + 10}
        rx="4"
        fill="none"
        stroke="#8900e1"
        strokeWidth="3"
        strokeDasharray="8 5"
      >
        <animate attributeName="stroke-dashoffset" values="0;26" dur="1.2s" repeatCount="indefinite" />
      </rect>
      <g transform={`translate(${x + w - 4}, ${y - 12})`}>
        <rect x="-74" y="0" width="78" height="16" rx="3" fill="#8900e1" />
        <text x="-35" y="11" textAnchor="middle" fontSize="8" fill="#fff" fontFamily="var(--font-press-start-2p), monospace">
          DECISION
        </text>
      </g>
    </g>
  );
}
