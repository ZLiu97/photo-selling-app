import { useEffect, useState } from "react";
import { getPhotos, deletePhoto } from "../api/api";

export default function Gallery() {
  const [photos, setPhotos] = useState([]);

  useEffect(() => {
    getPhotos().then(setPhotos);
  }, []);

  async function handleDelete(id) {
    await deletePhoto(id);
    setPhotos(photos.filter((p) => p.id !== id));
  }

  return (
    <div>
      <h2>Photo Gallery</h2>
      <div style={{ display: "flex", flexWrap: "wrap" }}>
        {photos.map((p) => (
          <div key={p.id} style={{ margin: "10px" }}>
            <img src={p.url} alt={p.title} width="200" />
            <p>{p.title}</p>
            <button onClick={() => handleDelete(p.id)}>Delete</button>
          </div>
        ))}
      </div>
    </div>
  );
}
