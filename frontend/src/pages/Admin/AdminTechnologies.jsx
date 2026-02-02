import { useEffect, useState, useCallback } from "react";
import axios from "../../api/axios";

const AdminTechnologies = () => {
  const [technologies, setTechnologies] = useState([]);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);

  const loadTechnologies = useCallback(async () => {
    try {
      const res = await axios.get("/technologies");
      setTechnologies(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTechnologies();
  }, [loadTechnologies]);

  const createTechnology = async (e) => {
    e.preventDefault();
    try {
      await axios.post("/admin/technologies", { name });
      setName("");
      loadTechnologies();
    } catch (err) {
      console.error(err);
    }
  };

  const deleteTechnology = async (techName) => {
    if (!window.confirm("Delete technology?")) return;
    try {
      const res = await axios.delete(`/admin/technologies/${techName}`);
      const data = res.data;
      loadTechnologies();
      alert(data.detail);
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) return <p>Loading technologies...</p>;

  return (
    <div style={{ padding: 20 }}>
      <h1>⚙ Manage Technologies</h1>

      <form onSubmit={createTechnology}>
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Technology name"
          required
        />
        <button type="submit">Add</button>
      </form>

      <ul>
        {technologies.map((t) => (
          <li key={t.name}>
            {t.name}{" "}
            <button onClick={() => deleteTechnology(t.name)}>❌</button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default AdminTechnologies;
