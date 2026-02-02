import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import axios from "../../api/axios";
import { useAuth } from "../../auth/useAuth";

const TeamDetails = () => {
  const { teamId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [team, setTeam] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    const fetchTeam = async () => {
      try {
        setLoading(true);
        const res = await axios.get(`/teams/${teamId}`);
        if (!cancelled) setTeam(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetchTeam();

    return () => {
      cancelled = true;
    };
  }, [teamId]);

  if (loading) return <p>Loading...</p>;
  if (!team) return <p>Team not found</p>;

  // Permissions
  const isMember = team.members.some((m) => m.id === user.id);
  const isLeader = team.members.some(
    (m) => m.id === user.id && m.role === "LEADER",
  );
  const isAdmin = user.role === "admin";

  //
  const refreshTeam = async () => {
    const res = await axios.get(`/teams/${teamId}`);
    setTeam(res.data);
  };

  const joinTeam = async () => {
    try {
      await axios.post(`/teams/${teamId}/join`);
      refreshTeam();
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || "Failed to join team");
    }
  };

  const leaveTeam = async () => {
    try {
      await axios.post(`/teams/${teamId}/leave`);
      refreshTeam();
    } catch (err) {
      console.error(err);
    }
  };

  const lockTeam = async () => {
    try {
      await axios.post(`/teams/${teamId}/lock`);
      refreshTeam();
    } catch (err) {
      console.error(err);
    }
  };

  const deleteTeam = async () => {
    try {
      await axios.delete(`/teams/${teamId}`);
      alert("Team deleted");
      navigate("/teams");
    } catch (err) {
      console.error(err);
    }
  };

  const removeMember = async (memberId) => {
    try {
      await axios.post(`/teams/${teamId}/remove/${memberId}`);
      refreshTeam();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ padding: 20, maxWidth: 600 }}>
      <h1>{team.team_name}</h1>

      <p>
        <strong>Project:</strong> {team.project_title}
      </p>

      {team.description && <p>{team.description}</p>}

      {team.course && (
        <p>
          <strong>Course:</strong> {team.course.name} ({team.course.code})
        </p>
      )}

      <p>
        Members: {team.members.length} / {team.max_size}
      </p>
      <p>Locked: {team.locked ? "Yes" : "No"}</p>
      {team.createdAt && <p>Created at: {team.createdAt}</p>}

      {/* ACTIONS */}
      <div
        style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}
      >
        {!isMember && <button onClick={joinTeam}>Join team</button>}
        {isMember && !isLeader && (
          <button onClick={leaveTeam}>Leave team</button>
        )}
        {(isLeader || isAdmin) && !team.locked && (
          <button onClick={lockTeam}>Lock Team</button>
        )}
        {(isLeader || isAdmin) && (
          <button
            onClick={deleteTeam}
            style={{ backgroundColor: "red", color: "#fff" }}
          >
            Delete Team
          </button>
        )}
      </div>

      <hr />

      {/* REQUIRED SKILLS */}
      <h3>Required skills</h3>
      {team.required_skills?.length === 0 ? (
        <p>No required skills defined.</p>
      ) : (
        <ul>
          {team.required_skills.map((s) => (
            <li key={s.name}>
              {s.name} — min level {s.min_level}
            </li>
          ))}
        </ul>
      )}

      <hr />

      {/* MEMBERS */}
      <h3>Members</h3>
      {team.members.length === 0 ? (
        <p>No members yet.</p>
      ) : (
        <ul>
          {team.members.map((m) => (
            <li key={m.id} style={{ marginBottom: 4 }}>
              {m.name} — <strong>{m.role}</strong>
              {(isLeader || isAdmin) && m.role !== "LEADER" && (
                <button
                  onClick={() => removeMember(m.id)}
                  style={{ marginLeft: 8 }}
                >
                  Remove
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default TeamDetails;
