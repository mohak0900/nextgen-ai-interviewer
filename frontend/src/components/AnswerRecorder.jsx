import { useRef, useState } from "react";

export default function AnswerRecorder({ onSubmit, disabled }) {
  const [recording, setRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [blob, setBlob] = useState(null);
  const mediaRecorder = useRef(null);
  const chunks = useRef([]);
  const timerRef = useRef(null);

  async function startRecording() {
    setBlob(null);
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const recorder = new MediaRecorder(stream);
    chunks.current = [];
    recorder.ondataavailable = (e) => chunks.current.push(e.data);
    recorder.onstop = () => {
      setBlob(new Blob(chunks.current, { type: "audio/webm" }));
      stream.getTracks().forEach((t) => t.stop());
    };
    recorder.start();
    mediaRecorder.current = recorder;
    setRecording(true);
    setSeconds(0);
    timerRef.current = setInterval(() => setSeconds((s) => s + 1), 1000);
  }

  function stopRecording() {
    mediaRecorder.current?.stop();
    clearInterval(timerRef.current);
    setRecording(false);
  }

  function fmt(s) {
    const m = String(Math.floor(s / 60)).padStart(2, "0");
    const r = String(s % 60).padStart(2, "0");
    return `${m}:${r}`;
  }

  return (
    <div className="border border-ink-700 rounded-md p-6 flex flex-col items-center gap-4">
      <div className="flex items-center gap-3">
        {recording && <span className="w-2 h-2 rounded-full bg-coral recording-dot" />}
        <span className="font-mono text-2xl tabular-nums text-paper">{fmt(seconds)}</span>
      </div>

      {!recording && !blob && (
        <button
          onClick={startRecording}
          disabled={disabled}
          className="bg-coral text-white px-6 py-2.5 rounded-md font-medium
                     hover:bg-coral/90 disabled:opacity-40 transition-colors focus-ring"
        >
          Record answer
        </button>
      )}

      {recording && (
        <button
          onClick={stopRecording}
          className="bg-ink-800 border border-coral text-coral px-6 py-2.5 rounded-md font-medium
                     hover:bg-ink-700 transition-colors focus-ring"
        >
          Stop
        </button>
      )}

      {blob && !recording && (
        <div className="flex items-center gap-3">
          <audio controls src={URL.createObjectURL(blob)} className="h-9" />
          <button
            onClick={() => onSubmit(blob)}
            className="bg-signal text-white px-5 py-2 rounded-md font-medium
                       hover:bg-signal/90 transition-colors focus-ring"
          >
            Submit answer
          </button>
          <button
            onClick={() => { setBlob(null); setSeconds(0); }}
            className="text-ink-600 text-sm underline hover:text-paper"
          >
            Re-record
          </button>
        </div>
      )}
    </div>
  );
}

