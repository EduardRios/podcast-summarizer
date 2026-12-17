const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

async function request(path, options) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error("Can't reach the server. Check that the backend is running.");
  }
  if (response.status === 422) throw new Error("Enter a full web address, starting with https://");
  if (!response.ok) throw new Error(`The server returned an error (${response.status}).`);
  return response.json();
}

export function startTask(url) {
  return request("/process", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
}

export function getTask(taskId) {
  return request(`/status/${taskId}`);
}
