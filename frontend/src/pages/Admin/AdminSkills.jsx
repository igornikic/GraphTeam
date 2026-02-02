import { useEffect, useState, useCallback } from "react";
import axios from "../../api/axios";

const AdminSkills = () => {
  const [skills, setSkills] = useState([]);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);

  const loadSkills = useCallback(async () => {
    try {
      const res = await axios.get("/skills");
      setSkills(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSkills();
  }, [loadSkills]);

  const createSkill = async (e) => {
    e.preventDefault();
    try {
      await axios.post("/admin/skills", { name });
      setName("");
      loadSkills();
    } catch (err) {
      console.error(err);
    }
  };

  const deleteSkill = async (skillName) => {
    if (!window.confirm("Delete skill?")) return;
    try {
      const res = await axios.delete(`/admin/skills/${skillName}`);
      const data = res.data;
      loadSkills();
      alert(data.detail);
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) return <p>Loading skills...</p>;

  return (
    <div style={{ padding: 20 }}>
      <h1>Manage Skills</h1>

      <form onSubmit={createSkill}>
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Skill name"
          required
        />
        <button type="submit">Add</button>
      </form>

      <ul>
        {skills.map((s) => (
          <li key={s.name}>
            {s.name} <button onClick={() => deleteSkill(s.name)}>❌</button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default AdminSkills;
