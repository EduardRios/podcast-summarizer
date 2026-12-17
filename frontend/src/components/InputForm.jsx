import { useState } from "react";

export default function InputForm({ onSubmit, disabled }) {
  const [url, setUrl] = useState("");

  function handleSubmit(event) {
    event.preventDefault();
    onSubmit(url.trim());
  }

  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="url">Episode link</label>
      <div className="field">
        <input
          id="url"
          type="url"
          placeholder="https://www.youtube.com/watch?v=..."
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          required
        />
        <button type="submit" disabled={disabled}>
          {disabled ? "Working..." : "Summarize"}
        </button>
      </div>
    </form>
  );
}
