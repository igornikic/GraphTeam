import { useEffect, useState, useCallback } from "react";
import axios from "../../api/axios";
import { useAuth } from "../../auth/useAuth";

const Recommendations = () => {
  const { user } = useAuth();

  const [bySkills, setBySkills] = useState([]);
  const [byTeams, setByTeams] = useState([]);
  const [bySkillLevel, setBySkillLevel] = useState([]);
  const [teamsForMe, setTeamsForMe] = useState([]);

  const [myTeams, setMyTeams] = useState([]);
  const [leaderTeams, setLeaderTeams] = useState([]);

  const [usersForTeams, setUsersForTeams] = useState({});

  const [collabPaths, setCollabPaths] = useState({});
  const [loading, setLoading] = useState(true);

  const fetchAll = useCallback(async () => {
    try {
      setLoading(true);

      const [skillsRes, teamsRes, skillLevelRes, teamsForUserRes, myTeamsRes] =
        await Promise.all([
          axios.get(`/recommendations/by-skills/${user.id}`),
          axios.get(`/recommendations/by-teams`),
          axios.get(`/recommendations/by-skill-level/${user.id}`),
          axios.get(`/recommendations/teams-for-user/${user.id}`),
          axios.get(`/users/me/teams`),
        ]);

      setBySkills(skillsRes.data);
      setByTeams(teamsRes.data);
      setBySkillLevel(skillLevelRes.data);
      setTeamsForMe(teamsForUserRes.data);
      setMyTeams(myTeamsRes.data);
    } catch (err) {
      console.error("Failed to load recommendations", err);
    } finally {
      setLoading(false);
    }
  }, [user.id]);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  useEffect(() => {
    // Filter only teams where user is leader AND team is not locked
    const leaders = myTeams.filter((t) => t.role === "LEADER" && !t.locked);
    setLeaderTeams(leaders);
  }, [myTeams]);

  // USERS FOR EACH LEADER TEAM
  useEffect(() => {
    if (leaderTeams.length === 0) {
      setUsersForTeams({});
      return;
    }

    const fetchUsersForLeaderTeams = async () => {
      try {
        const results = await Promise.all(
          leaderTeams.map((team) =>
            axios
              .get(`/recommendations/users-for-team/${team.id}`)
              .then((res) => ({
                teamId: team.id,
                users: res.data,
              })),
          ),
        );

        const mapped = {};
        results.forEach((r) => {
          mapped[r.teamId] = r.users;
        });

        setUsersForTeams(mapped);
      } catch (err) {
        console.error("Failed to load users for leader teams", err);
      }
    };

    fetchUsersForLeaderTeams();
  }, [leaderTeams]);

  // COLLAB PATH
  const fetchCollabPath = async (otherUserId) => {
    try {
      const res = await axios.get(
        `/recommendations/colab-path/${user.id}/${otherUserId}`,
      );
      setCollabPaths((prev) => ({
        ...prev,
        [otherUserId]: res.data,
      }));
    } catch {
      console.error("Failed to load collaboration path");
    }
  };

  const invite = async (teamId, userId) => {
    try {
      await axios.post(`/teams/${teamId}/invite/${userId}`);
      alert("Invitation sent");
    } catch {
      alert("Could not invite user");
    }
  };

  if (loading) return <p>Loading recommendations...</p>;

  // Helper render
  const renderUser = (r, extra, teamId = null) => (
    <li key={r.user.id} style={{ marginBottom: 12 }}>
      <strong>{r.user.name}</strong> ({r.user.email})
      <div style={{ fontSize: 14, opacity: 0.8 }}>{extra}</div>
      <div style={{ marginTop: 6 }}>
        {/* View connection button */}
        {collabPaths[r.user.id] ? (
          <div style={{ fontSize: 13, opacity: 0.7 }}>
            Connected with {collabPaths[r.user.id].length} collaboration path(s)
          </div>
        ) : (
          <button onClick={() => fetchCollabPath(r.user.id)}>
            View connection
          </button>
        )}

        {/* Invite button for leader teams */}
        {teamId && (
          <button
            style={{ marginLeft: 10 }}
            onClick={() => invite(teamId, r.user.id)}
          >
            Invite to team
          </button>
        )}
      </div>
    </li>
  );

  return (
    <div style={{ padding: 20 }}>
      <h1>Recommendations</h1>

      {/* ================= BY SKILLS ================= */}
      <h2>Based on shared skills</h2>
      <ul>
        {bySkills.length === 0 && <p>No skill-based recommendations.</p>}
        {bySkills.map((r) => renderUser(r, `${r.common_skills} common skills`))}
      </ul>

      <hr />

      {/* ================= BY TEAMS ================= */}
      <h2>Based on team collaboration</h2>
      <ul>
        {byTeams.length === 0 && <p>No team-based recommendations.</p>}
        {byTeams.map((r) => renderUser(r, `${r.shared_teams} shared teams`))}
      </ul>

      <hr />

      {/* ================= BY SKILL LEVEL ================= */}
      <h2>Top skill matches</h2>
      <ul>
        {bySkillLevel.length === 0 && <p>No user suggestions.</p>}
        {bySkillLevel.map((r) =>
          renderUser(
            r,
            `Total matching skill level: ${Number(r.score || 0).toFixed(2)}`,
          ),
        )}
      </ul>

      <hr />

      {/* ================= TEAMS FOR USER ================= */}
      <h2>Recommended teams</h2>
      <ul>
        {teamsForMe.length === 0 && <p>No team recommendations.</p>}
        {teamsForMe.map((r) => (
          <li key={r.team.id} style={{ marginBottom: 12 }}>
            <strong>{r.team.name}</strong>
            <div style={{ fontSize: 14, opacity: 0.8 }}>
              Requirements met: {r.matched} / {r.total_required}
            </div>
            <div style={{ marginTop: 6 }}>
              <a href={`/teams/${r.team.id}`} style={{ marginRight: 10 }}>
                Details
              </a>
            </div>
          </li>
        ))}
      </ul>

      {/* ================= USERS FOR LEADER TEAMS ================= */}
      {leaderTeams.map((team) => (
        <div key={team.id}>
          <hr />
          <h2>Recommended users for team {team.team_name}</h2>

          {(!usersForTeams[team.id] || usersForTeams[team.id].length === 0) && (
            <p>No recommendations for this team.</p>
          )}

          <ul>
            {usersForTeams[team.id]?.map((r) =>
              renderUser(
                r,
                `Requirements met: ${r.matched} / ${r.total_required}`,
                team.id,
              ),
            )}
          </ul>
        </div>
      ))}
    </div>
  );
};

export default Recommendations;
