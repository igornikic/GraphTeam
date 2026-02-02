import { useEffect, useState, useCallback } from "react";
import { Link } from "react-router-dom";
import axios from "../../api/axios";
import CreateTeam from "./CreateTeam";

const Teams = () => {
  const [teams, setTeams] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);

  const fetchTeams = useCallback(async () => {
    try {
      setLoading(true);

      const res = await axios.get("/teams/");
      setTeams(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTeams();
  }, [fetchTeams]);

  if (loading) return <p>Loading teams...</p>;

  return (
    <div style={{ padding: 20 }}>
      <h1>Teams</h1>

      <ul>
        {teams.map((t) => (
          <li key={t.id}>
            <strong>{t.team_name}</strong> — {t.project_title}{" "}
            {t.course && `(${t.course.name} / ${t.course.code})`}{" "}
            <Link to={`/teams/${t.id}`}>Details</Link>
          </li>
        ))}
      </ul>

      <hr />

      <button onClick={() => setShowCreate((prev) => !prev)}>
        {showCreate ? "Close Create Team" : "Create New Team"}
      </button>

      {showCreate && (
        <CreateTeam onCreated={fetchTeams} setShowCreate={setShowCreate} />
      )}
    </div>
  );
};

export default Teams;
