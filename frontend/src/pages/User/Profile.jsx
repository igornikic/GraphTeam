import { useState, useEffect } from "react";
import axios from "../../api/axios";
import { Link } from "react-router-dom";
import { useAuth } from "../../auth/useAuth";

const Profile = () => {
  const { user } = useAuth();

  const [availableSkills, setAvailableSkills] = useState([]);
  const [skillName, setSkillName] = useState("");

  const [level, setLevel] = useState(1);
  const currentYear = new Date().getFullYear();
  const [since, setSince] = useState(currentYear);

  const [skills, setSkills] = useState([]);
  const [courses, setCourses] = useState([]);
  const [teams, setTeams] = useState([]);
  const [invitations, setInvitations] = useState([]);

  useEffect(() => {
    const loadCourses = async () => {
      try {
        const res = await axios.get("/users/me/courses");
        setCourses(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    const loadSkills = async () => {
      try {
        const res = await axios.get("/users/me/skills");
        setSkills(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    const loadTeams = async () => {
      try {
        const res = await axios.get("/users/me/teams");
        setTeams(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    const loadAvailableSkills = async () => {
      try {
        const res = await axios.get("/skills");
        setAvailableSkills(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    const loadInvites = async () => {
      try {
        const res = await axios.get("/users/me/invitations");
        setInvitations(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    loadInvites();
    loadCourses();
    loadSkills();
    loadAvailableSkills();
    loadTeams();
  }, []);

  const addSkill = async (e) => {
    e.preventDefault();

    try {
      await axios.post("/relations/user-skill", {
        user_id: user.id,
        skill_name: skillName,
        level: Number(level),
        since: Number(since),
      });

      setSkillName("");
      setLevel(1);

      const res = await axios.get("/users/me/skills");
      setSkills(res.data);
    } catch (err) {
      console.log(err.response?.data?.detail || "Error adding skill");
    }
  };

  const acceptInvite = async (inviteId) => {
    try {
      await axios.post(`/users/me/invitations/${inviteId}/accept`);

      setInvitations((prev) => prev.filter((i) => i.id !== inviteId));

      const res = await axios.get("/users/me/teams");
      setTeams(res.data);
    } catch (err) {
      console.error("Error accepting invite", err);
    }
  };

  const declineInvite = async (inviteId) => {
    try {
      await axios.post(`/users/me/invitations/${inviteId}/decline`);

      setInvitations((prev) => prev.filter((i) => i.id !== inviteId));
    } catch (err) {
      console.error("Error declining invite", err);
    }
  };

  return (
    <div style={{ padding: 20 }}>
      <h1>My Profile</h1>
      <p>
        <strong>Name:</strong> {user.name}
      </p>
      <p>
        <strong>Email:</strong> {user.email}
      </p>

      <hr />

      <h3>My Courses</h3>
      <ul>
        {courses.map((c) => (
          <li key={c.code}>
            {c.code} - {c.name}
          </li>
        ))}
      </ul>

      <hr />

      <h3>My Teams</h3>
      {teams.length === 0 ? (
        <p>You are not a member of any teams yet.</p>
      ) : (
        <ul>
          {teams.map((t) => (
            <li key={t.id}>
              <strong>{t.team_name}</strong> ({t.project_title}) - Role:{" "}
              {t.role} {t.locked && <span>🔒 Locked</span>}
              <br />
              <Link to={`/teams/${t.id}`}>Details</Link>
            </li>
          ))}
        </ul>
      )}

      <hr />

      <h3>Invitations</h3>
      {invitations.length === 0 ? (
        <p>No pending invitations.</p>
      ) : (
        <ul>
          {invitations.map((i) => (
            <li key={i.id}>
              <strong>{i.team_name}</strong> — {i.project_title}{" "}
              <Link to={`/teams/${i.id}`}>Details</Link>
              <br />
              <button onClick={() => acceptInvite(i.id)}>Accept</button>{" "}
              <button onClick={() => declineInvite(i.id)}>Decline</button>
            </li>
          ))}
        </ul>
      )}

      <hr />

      <h3>My Skills</h3>
      <ul>
        {skills.map((s) => (
          <li key={s.name}>
            {s.name} (Level: {s.level}, Since: {s.since})
          </li>
        ))}
      </ul>

      <hr />

      <h3>Add / Update Skill</h3>
      <form onSubmit={addSkill}>
        <select
          value={skillName}
          onChange={(e) => setSkillName(e.target.value)}
          required
        >
          <option value="" disabled>
            Select a skill
          </option>
          {availableSkills.map((s) => (
            <option key={s.name} value={s.name}>
              {s.name}
            </option>
          ))}
        </select>

        <input
          type="number"
          min="1"
          max="5"
          value={level}
          onChange={(e) => setLevel(e.target.value)}
        />

        <input
          type="number"
          value={since}
          min={1950}
          max={currentYear}
          onChange={(e) => setSince(e.target.value)}
        />

        <button type="submit">Save skill</button>
      </form>
    </div>
  );
};

export default Profile;
