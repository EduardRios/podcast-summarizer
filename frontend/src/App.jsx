import { useEffect, useState } from "react";
import { getTask, startTask } from "./api";
import InputForm from "./components/InputForm";
import Progress from "./components/Progress";

const POLL_INTERVAL = 2000;

export default function App() {
  const [taskId, setTaskId] = useState(null);
  const [task, setTask] = useState(null);
  const [error, setError] = useState(null);

  const working = task !== null && !["done", "failed"].includes(task.status) && !error;

  async function handleSubmit(url) {
    setError(null);
    setTaskId(null);
    setTask({ status: "pending" });
    try {
      const { task_id } = await startTask(url);
      setTaskId(task_id);
    } catch (err) {
      setTask(null);
      setError(err.message);
    }
  }

  // Ask for the status until the task ends.
  useEffect(() => {
    if (!taskId) return;
    let timer;
    let active = true;

    async function poll() {
      try {
        const latest = await getTask(taskId);
        if (!active) return;
        setTask(latest);
        if (latest.status === "failed") setError(latest.error);
        else if (latest.status !== "done") timer = setTimeout(poll, POLL_INTERVAL);
      } catch (err) {
        if (active) setError(err.message);
      }
    }

    poll();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [taskId]);

  return (
    <main>
      <h1>Podcast Summarizer</h1>
      <p>Paste a link to an episode to get a written explanation of its main topics.</p>

      <InputForm onSubmit={handleSubmit} disabled={working} />

      {error && <p className="error" role="alert">{error}</p>}
      {working && <Progress status={task.status} />}

      {task?.status === "done" && (
        <article>
          <h2>Main topics</h2>
          <ul>
            {task.topics.map((topic) => (
              <li key={topic}>{topic}</li>
            ))}
          </ul>
          <h2>Explanation</h2>
          <p className="explanation">{task.explanation}</p>
        </article>
      )}
    </main>
  );
}
