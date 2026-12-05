"use client";

import { useEffect, useRef, useState } from "react";
import { type IntroSound, playIntroSound } from "@/lib/introSound";
import { Bobcat } from "./Bobcat";

// Seconds. Keep in sync with the percentages in globals.css (.voxu-intro keyframes, 6.4s).
const INTRO_SECONDS = 6.4;
const ROARS: [number, number][] = [
  [1.1, 0.9],
  [2.3, 1.25],
];
const FANFARE_AT = 3.6;

function Ring({ children }: { children: React.ReactNode }) {
  return (
    <div className="voxu-ring relative mx-auto aspect-square w-[min(78vw,420px)]">
      <div className="voxu-rays absolute inset-[-30%] rounded-full" />
      <svg viewBox="0 0 400 400" className="absolute inset-0 h-full w-full" aria-hidden="true">
        <defs>
          <linearGradient id="voxuGold" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#f6e7a1" />
            <stop offset="0.5" stopColor="#c9a227" />
            <stop offset="1" stopColor="#8a6a12" />
          </linearGradient>
          <path id="voxuArc" d="M 70 200 A 130 130 0 0 1 330 200" />
        </defs>
        {/* film-strip ring */}
        <circle cx="200" cy="200" r="168" fill="#1a0330" stroke="url(#voxuGold)" strokeWidth="14" />
        <circle cx="200" cy="200" r="168" fill="none" stroke="#1a0330" strokeWidth="6" strokeDasharray="6 10" />
        <circle cx="200" cy="200" r="150" fill="#2b0650" stroke="url(#voxuGold)" strokeWidth="5" />
        <circle cx="200" cy="200" r="124" fill="#57068c" stroke="#8900e1" strokeWidth="3" />
        <text
          fontSize="30"
          fill="url(#voxuGold)"
          fontFamily="var(--font-press-start-2p), monospace"
          letterSpacing="8"
        >
          <textPath href="#voxuArc" startOffset="50%" textAnchor="middle">
            VOXU
          </textPath>
        </text>
        {/* ribbon */}
        <path d="M52 300 L96 290 L96 336 L52 346 L68 322 Z" fill="#8a6a12" />
        <path d="M348 300 L304 290 L304 336 L348 346 L332 322 Z" fill="#8a6a12" />
        <path d="M92 286 Q200 318 308 286 L308 332 Q200 364 92 332 Z" fill="url(#voxuGold)" stroke="#5c4508" strokeWidth="2" />
        <text
          x="200"
          y="331"
          textAnchor="middle"
          fontSize="13"
          fill="#3a1060"
          fontFamily="var(--font-press-start-2p), monospace"
          letterSpacing="2"
        >
          VOX STUDENTIUM
        </text>
      </svg>
      <div className="absolute inset-[22%] flex items-center justify-center">{children}</div>
    </div>
  );
}

export function VoxuIntro({ onDone }: { onDone: () => void }) {
  const [phase, setPhase] = useState<"gate" | "playing">("gate");
  const sound = useRef<IntroSound | null>(null);
  const timer = useRef<number | null>(null);

  function finish() {
    if (timer.current) window.clearTimeout(timer.current);
    sound.current?.stop();
    sound.current = null;
    try {
      window.sessionStorage.setItem("voxu-intro-seen", "1");
    } catch {
      // storage can be unavailable (private mode); the intro just shows again
    }
    onDone();
  }

  async function start() {
    setPhase("playing");
    timer.current = window.setTimeout(finish, INTRO_SECONDS * 1000);
    try {
      sound.current = await playIntroSound({ roars: ROARS, fanfareAt: FANFARE_AT });
    } catch {
      // sound is a nice-to-have; the animation still plays
    }
  }

  useEffect(
    () => () => {
      if (timer.current) window.clearTimeout(timer.current);
      sound.current?.stop();
    },
    [],
  );

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") finish();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  return (
    <div
      className={`voxu-intro fixed inset-0 z-[100] flex flex-col items-center justify-center overflow-hidden ${
        phase === "playing" ? "is-playing" : ""
      }`}
      role="dialog"
      aria-modal="true"
      aria-label="VoxU intro"
    >
      <Ring>
        <div className="voxu-bobcat w-full">
          <Bobcat className="h-full w-full drop-shadow-[0_6px_0_rgba(0,0,0,0.35)]" />
        </div>
      </Ring>

      <div className="voxu-tagline mt-6 text-center">
        <div className="font-pixel text-[clamp(14px,3vw,22px)] tracking-[0.35em] text-[#f6e7a1]">
          VOICE OF NYU
        </div>
        <div className="mt-2 text-[12px] text-[#d8c3ee]">
          Hear how students feel before the decision is final.
        </div>
      </div>

      {phase === "gate" ? (
        <div className="mt-8 flex flex-col items-center gap-3">
          <button
            type="button"
            onClick={start}
            className="rounded px-6 py-3 font-pixel text-[11px] uppercase tracking-widest text-white shadow-[3px_3px_0_#000] transition-transform hover:scale-105 active:translate-y-px"
            style={{ background: "#8900e1" }}
            autoFocus
          >
            ▶ Enter VoxU
          </button>
          <button
            type="button"
            onClick={finish}
            className="text-[11px] text-[#bfa6d8] underline decoration-dotted hover:text-white"
          >
            Skip intro
          </button>
        </div>
      ) : (
        <button
          type="button"
          onClick={finish}
          className="absolute right-5 bottom-5 rounded border border-white/30 px-3 py-1 text-[11px] text-white/80 hover:bg-white/10"
        >
          Skip ▸
        </button>
      )}
    </div>
  );
}
