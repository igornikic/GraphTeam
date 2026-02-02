const API_URL = "http://localhost:8000";

export async function connection() {
  const res = await fetch(`${API_URL}/connection`);
  return res.json();
}
