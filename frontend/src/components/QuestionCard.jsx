import { useEffect, useRef } from "react";

export default function QuestionCard({
  question,
  category,
  index,
  audioUrl,
}) {
  const audioRef = useRef(null);

  useEffect(() => {
    if (!audioRef.current || !audioUrl) return;

    audioRef.current.load();

    audioRef.current.play().catch((err) => {
      console.log("Autoplay prevented:", err);
    });
  }, [audioUrl]);

  return (
    <div className="border border-ink-700 rounded-md p-8 bg-ink-900/50">
      <div className="flex items-center gap-3 mb-5 font-mono text-xs uppercase tracking-widest">
        <span className="text-ink-600">
          Q{String(index).padStart(2, "0")}
        </span>

        <span className="text-ink-600">
          {category?.replace(/_/g, " ")}
        </span>

        {audioUrl && (
          <audio
            ref={audioRef}
            controls
            src={audioUrl}
            className="h-7 ml-auto"
          />
        )}
      </div>

      <p className="font-display text-2xl leading-snug text-paper">
        {question}
      </p>
    </div>
  );
}