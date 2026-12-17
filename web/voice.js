// Jarvis's voice in the window: once his answer is written, he talks you through it, sentence by sentence.
// (chat.js gets the spoken version from the server and feeds it in here.)
// The server turns each piece of text into sound (/api/speak); here we play the sounds in order,
// add a small "AI" echo, and tell the sphere how loud he is so it moves with his voice.
// The speaker button (top right of the sphere) turns the voice on or off.
import { setMood, setVoiceLevel } from "./sphere.js";

const button = document.getElementById("speaker");

let enabled = false;                                       // does the server have a voice?
let voiceOn = localStorage.getItem("jarvis-voice") !== "off";
let echo = 0;                                              // echo strength from config.toml

let ctx = null;          // the Web Audio "sound card", made on first use
let input = null;        // where each sentence's sound goes in
let analyser = null;     // measures loudness for the sphere
let current = null;      // the sentence playing right now

let buffer = "";         // reply text not spoken yet
let collecting = false;  // true while a reply is being written
let queue = [];          // pieces waiting: each is a promise of decoded sound
let playing = false;
let round = 0;           // goes up on stop(), so old pieces still loading are thrown away

// --- Settings from the server, and the speaker button ---
fetch("/api/voice").then((r) => r.json()).then((v) => {
  enabled = v.enabled;
  echo = v.echo;
  button.hidden = !enabled;
  showButton();
}).catch(() => { button.hidden = true; });

function showButton() {
  button.classList.toggle("muted", !voiceOn);
  button.title = voiceOn ? "Voice on (click to mute)" : "Voice off (click to turn on)";
}

button.onclick = () => {
  voiceOn = !voiceOn;
  localStorage.setItem("jarvis-voice", voiceOn ? "on" : "off");
  showButton();
  if (!voiceOn) stop();   // muting silences him at once
};

const speaking = () => enabled && voiceOn;

// --- Build the sound path once: voice -> warmer bass -> (dry + echo) -> loudness meter -> speakers ---
function setup() {
  if (ctx) return;
  ctx = new AudioContext();

  input = ctx.createBiquadFilter();       // a gentle lift of the low notes: a deeper, fuller voice
  input.type = "lowshelf";
  input.frequency.value = 220;
  input.gain.value = 3;

  analyser = ctx.createAnalyser();
  analyser.fftSize = 512;
  analyser.connect(ctx.destination);
  input.connect(analyser);                // the normal ("dry") voice

  const delay = ctx.createDelay(1);       // the echo: the voice again, 0.07 s later, fading
  delay.delayTime.value = 0.07;
  const feedback = ctx.createGain();
  feedback.gain.value = 0.25;
  const wet = ctx.createGain();
  wet.gain.value = echo;
  input.connect(delay);
  delay.connect(feedback);
  feedback.connect(delay);
  delay.connect(wet);
  wet.connect(analyser);

  meter();
}

// Every frame: how loud is he right now? (0 = silent, 1 = loud) -> the sphere
function meter() {
  const data = new Uint8Array(analyser.fftSize);
  const tick = () => {
    analyser.getByteTimeDomainData(data);
    let sum = 0;
    for (const v of data) sum += ((v - 128) / 128) ** 2;
    setVoiceLevel(Math.min(Math.sqrt(sum / data.length) * 4, 1));
    requestAnimationFrame(tick);
  };
  tick();
}

// --- Called by chat.js: begin() when a message is sent, feed() for each piece, finish() at the end ---
export function begin() {
  stop();
  if (!speaking()) return;
  setup();
  ctx.resume();     // must happen right after the click/Enter, or the browser blocks sound
  collecting = true;
}

// As the text streams in, cut off a piece to speak as soon as one is ready:
//  - a sentence: ends at . ! ? with a space after it (so "3.14" stays whole), or a new line; 12+ chars
//  - a long clause: ends at , ; : with a space after it, once 40+ chars have built up
// Short pieces wait for more text, so his voice doesn't sound choppy.
export function feed(piece) {
  if (!collecting) return;
  buffer += piece;
  const ends = /[.!?]+["')\]]*(?=\s)|\n|[,;:](?=\s)/g;
  let m;
  while ((m = ends.exec(buffer))) {
    const end = m.index + m[0].length;
    const text = buffer.slice(0, end).trim();
    const isClause = /[,;:]/.test(m[0]);
    if (text.length >= (isClause ? 25 : 8)) {   // start with a short first piece, so he starts talking sooner
      say(text);
      buffer = buffer.slice(end);
      ends.lastIndex = 0;
    }
  }
}

export function finish() {
  if (!collecting) return;
  collecting = false;
  if (buffer.trim()) say(buffer.trim());   // whatever is left at the end
  buffer = "";
  if (!playing && !queue.length) setMood("idle");
}

export function isOn() {
  return speaking();
}

export function isSpeaking() {
  return playing || queue.length > 0;
}

// Stop talking now: used by the speaker button, a new message, and New chat.
export function stop() {
  round++;
  buffer = "";
  collecting = false;
  queue = [];
  if (current) { current.onended = null; current.stop(); current = null; }
  if (playing) setMood("idle");
  playing = false;
}

// --- The queue: ask the server for each piece right away, but play them in order ---
function say(text) {
  const myRound = round;
  const sound = fetch("/api/speak", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  })
    .then((r) => (r.status === 200 ? r.arrayBuffer() : null))
    .then((data) => (data && myRound === round ? ctx.decodeAudioData(data) : null))
    .catch(() => null);   // if one piece fails, skip it and keep going
  queue.push(sound);
  if (!playing) playNext();
}

async function playNext() {
  const myRound = round;
  if (!queue.length) {
    playing = false;
    if (!collecting) setMood("idle");   // done writing and done speaking
    return;
  }
  playing = true;
  const sound = await queue[0];
  if (myRound !== round) return;   // stop() was called while this was loading
  queue.shift();
  if (!sound) return playNext();

  setMood("talking");
  current = ctx.createBufferSource();
  current.buffer = sound;
  current.connect(input);
  current.onended = () => { current = null; playNext(); };
  current.start();
}
