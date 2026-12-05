// Intro audio. Plays /intro-sound.mp3 if the project ships one (only add audio you have the
// rights to); otherwise synthesises an original growl-roar + brass fanfare with Web Audio.

const CUSTOM_SOUND = "/intro-sound.mp3";

type Ctx = AudioContext;

function noiseBuffer(ctx: Ctx, seconds: number): AudioBuffer {
  const buffer = ctx.createBuffer(1, Math.floor(ctx.sampleRate * seconds), ctx.sampleRate);
  const data = buffer.getChannelData(0);
  let last = 0;
  for (let i = 0; i < data.length; i++) {
    // brown-ish noise: rumbly rather than hissy
    last = (last + 0.04 * (Math.random() * 2 - 1)) / 1.02;
    data[i] = last * 3.2;
  }
  return buffer;
}

/** One growl-roar: rumbling noise + a gliding sawtooth through a sweeping low-pass filter. */
function roar(ctx: Ctx, out: AudioNode, start: number, duration: number, size: number) {
  const env = ctx.createGain();
  env.gain.setValueAtTime(0.0001, start);
  env.gain.exponentialRampToValueAtTime(0.9 * size, start + 0.12);
  env.gain.setValueAtTime(0.9 * size, start + duration * 0.55);
  env.gain.exponentialRampToValueAtTime(0.0001, start + duration);

  const filter = ctx.createBiquadFilter();
  filter.type = "lowpass";
  filter.Q.value = 6;
  filter.frequency.setValueAtTime(220, start);
  filter.frequency.exponentialRampToValueAtTime(1400 * size, start + duration * 0.35);
  filter.frequency.exponentialRampToValueAtTime(260, start + duration);

  const noise = ctx.createBufferSource();
  noise.buffer = noiseBuffer(ctx, duration + 0.1);

  const growl = ctx.createOscillator();
  growl.type = "sawtooth";
  growl.frequency.setValueAtTime(70, start);
  growl.frequency.linearRampToValueAtTime(115, start + duration * 0.3);
  growl.frequency.linearRampToValueAtTime(55, start + duration);
  const growlGain = ctx.createGain();
  growlGain.gain.value = 0.35;

  // fast tremolo gives the throaty rattle
  const flutter = ctx.createOscillator();
  flutter.frequency.value = 28;
  const flutterDepth = ctx.createGain();
  flutterDepth.gain.value = 0.35 * size;
  flutter.connect(flutterDepth).connect(env.gain);

  noise.connect(filter);
  growl.connect(growlGain).connect(filter);
  filter.connect(env).connect(out);
  for (const node of [noise, growl, flutter]) {
    node.start(start);
    node.stop(start + duration + 0.05);
  }
}

/** A short brass-style fanfare: rising triads on detuned sawtooths. */
function fanfare(ctx: Ctx, out: AudioNode, start: number) {
  const notes: [number, number, number[]][] = [
    // [offset s, length s, frequencies]
    [0, 0.22, [261.63, 329.63, 392.0]],
    [0.24, 0.22, [261.63, 329.63, 392.0]],
    [0.48, 0.9, [349.23, 440.0, 523.25]],
    [1.42, 1.4, [392.0, 493.88, 587.33, 783.99]],
  ];
  for (const [offset, length, freqs] of notes) {
    const t = start + offset;
    const env = ctx.createGain();
    env.gain.setValueAtTime(0.0001, t);
    env.gain.exponentialRampToValueAtTime(0.22, t + 0.04);
    env.gain.setValueAtTime(0.2, t + length * 0.7);
    env.gain.exponentialRampToValueAtTime(0.0001, t + length);
    const tone = ctx.createBiquadFilter();
    tone.type = "lowpass";
    tone.frequency.setValueAtTime(900, t);
    tone.frequency.linearRampToValueAtTime(2600, t + 0.08);
    tone.connect(env).connect(out);
    for (const f of freqs) {
      for (const detune of [-7, 7]) {
        const osc = ctx.createOscillator();
        osc.type = "sawtooth";
        osc.frequency.value = f;
        osc.detune.value = detune;
        osc.connect(tone);
        osc.start(t);
        osc.stop(t + length + 0.05);
      }
    }
  }
}

export interface IntroSound {
  stop: () => void;
}

/** Start the intro sound. Must be called from a user gesture (browser autoplay rules). */
export async function playIntroSound(timing: {
  roars: [number, number][];
  fanfareAt: number;
}): Promise<IntroSound> {
  try {
    const head = await fetch(CUSTOM_SOUND, { method: "HEAD" });
    if (head.ok && (head.headers.get("content-type") ?? "").startsWith("audio")) {
      const audio = new Audio(CUSTOM_SOUND);
      await audio.play();
      return { stop: () => audio.pause() };
    }
  } catch {
    // fall through to the synthesised sound
  }

  const AudioCtor =
    window.AudioContext ??
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AudioCtor) return { stop: () => {} };
  const ctx = new AudioCtor();
  await ctx.resume();
  const master = ctx.createGain();
  master.gain.value = 0.55;
  const compressor = ctx.createDynamicsCompressor();
  master.connect(compressor).connect(ctx.destination);

  const now = ctx.currentTime + 0.05;
  timing.roars.forEach(([at, length], i) => {
    roar(ctx, master, now + at, length, i === timing.roars.length - 1 ? 1 : 0.75);
  });
  fanfare(ctx, master, now + timing.fanfareAt);
  return {
    stop: () => {
      master.gain.setTargetAtTime(0, ctx.currentTime, 0.08);
      window.setTimeout(() => void ctx.close(), 400);
    },
  };
}
