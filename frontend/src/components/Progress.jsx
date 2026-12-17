const STEPS = [
  ["downloading", "Download the audio"],
  ["transcribing", "Transcribe the speech"],
  ["cleaning", "Clean the transcript"],
  ["finding topics", "Find the main topics"],
  ["explaining", "Write the explanation"],
];

export default function Progress({ status }) {
  const current = STEPS.findIndex(([name]) => name === status);

  return (
    <ol className="progress">
      {STEPS.map(([name, label], index) => (
        <li
          key={name}
          className={index < current ? "finished" : undefined}
          aria-current={index === current ? "step" : undefined}
        >
          {label}
        </li>
      ))}
    </ol>
  );
}
