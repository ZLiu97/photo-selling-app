import { useState } from "react";
import { uploadPhoto } from "../api/api";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    if (!file) return alert("Choose a file first!");
    const res = await uploadPhoto(file, title);
    alert("Uploaded: " + res.title);
  }

  return (
    <form onSubmit={handleSubmit}>
      <h2>Upload Photo</h2>
      <input type="text" placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button type="submit">Upload</button>
    </form>
  );
}
