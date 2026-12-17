// The microphone buttons. Not working yet: they need Whisper (speech-to-text), a later download.
// Everything about the microphone lives here, so Whisper can be plugged in later in one place.
//   - Mic button        = dictation: you talk, your words appear in the typing box.
//   - Waveform button   = voice conversation: you talk, he answers out loud, like a phone call.
import { toast } from "./toast.js";

const SOON = "Coming next: needs the Whisper download.";

export const micReady = false;   // becomes true once Whisper is installed

// Later: record from the microphone, send it to the server, put the words in the box.
export function startDictation() {
  toast(`Dictation. ${SOON}`);
}

// Later: listen, send what you said, speak the answer, listen again...
export function startVoiceConversation() {
  toast(`Voice conversation. ${SOON}`);
}

for (const id of ["mic", "voice-mode"]) {
  document.getElementById(id).classList.toggle("soon", !micReady);
}
document.getElementById("mic").onclick = startDictation;
document.getElementById("voice-mode").onclick = startVoiceConversation;
