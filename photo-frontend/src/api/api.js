const API_URL = "http://127.0.0.1:5000"; // Flask backend

// Helper to add auth header
function getAuthHeaders() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// Login
export async function login(username, password) {
  const res = await fetch(`${API_URL}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  return res.json();
}

// Register
export async function register(username, password) {
  const res = await fetch(`${API_URL}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  return res.json();
}

// Get photos
export async function getPhotos() {
  const res = await fetch(`${API_URL}/photos`);
  if (!res.ok) throw new Error("Network error");
  return res.json();
}

// Upload photo
export async function uploadPhoto(file, title) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("title", title);

  const res = await fetch(`${API_URL}/photos`, {
    method: "POST",
    headers: getAuthHeaders(),
    body: formData,
  });
  return res.json();
}

// Delete photo
export async function deletePhoto(id) {
  const res = await fetch(`${API_URL}/photos/${id}`, {
    method: "DELETE",
    headers: getAuthHeaders(),
  });
  return res.json();
}
