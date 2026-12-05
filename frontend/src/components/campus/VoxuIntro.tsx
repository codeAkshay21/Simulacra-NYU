"use client";

import { useEffect, useRef, useState } from "react";

const VIDEO = "/voxu-intro.mp4";
const POSTER = "/voxu-intro-poster.jpg";

/** Full-screen VoxU intro video. Browsers only allow sound after a click, so it opens on
 * a poster frame with an "Enter VoxU" button, then plays the video with its audio. */
export function VoxuIntro({ onDone }: { onDone: () => void }) {
  const [phase, setPhase] = useState<"gate" | "playing" | "leaving">("gate");
  const video = useRef<HTMLVideoElement>(null);

  function finish() {
    video.current?.pause();
    try {
      window.sessionStorage.setItem("voxu-intro-seen", "1");
    } catch {
      // storage can be unavailable (private mode); the intro just shows again
    }
    setPhase("leaving");
    window.setTimeout(onDone, 450);
  }

  async function start() {
    setPhase("playing");
    const v = video.current;
    if (!v) return;
    v.currentTime = 0;
    v.muted = false;
    try {
      await v.play();
    } catch {
      // sound blocked: play muted rather than not at all
      v.muted = true;
      await v.play().catch(finish);
    }
  }

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") finish();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  return (
    <div
      className={`fixed inset-0 z-[100] flex items-center justify-center bg-black transition-opacity duration-500 ${
        phase === "leaving" ? "opacity-0" : "opacity-100"
      }`}
      role="dialog"
      aria-modal="true"
      aria-label="VoxU intro"
    >
      <video
        ref={video}
        src={VIDEO}
        poster={POSTER}
        playsInline
        preload="auto"
        onEnded={finish}
        className="h-full w-full object-contain"
      />

      {phase === "gate" ? (
        <div className="absolute inset-x-0 bottom-4 flex flex-col items-center gap-2">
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
