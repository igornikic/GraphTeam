import { useAuth } from "../../auth/useAuth";
import { Link } from "react-router-dom";

const Dashboard = () => {
  const { user, logout } = useAuth();

  return (
    <div style={{ padding: 20 }}>
      <h1>Welcome, {user.name} 👋</h1>
      <p>
        Role: <strong>{user.role}</strong>
      </p>

      {user.role === "student" && (
        <>
          <hr />
          <h3>Quick actions</h3>
          <ul>
            <li>
              <Link to="/courses">📚 Courses</Link>
            </li>
            <li>
              <Link to="/profile">👤 My profile</Link>
            </li>
            <li>
              <Link to="/teams">👥 Teams</Link>
            </li>
            <li>
              <Link to="/recommendations">✨ Recommendations</Link>
            </li>
          </ul>
        </>
      )}

      {user.role === "admin" && (
        <>
          <hr />
          <h3>Admin panel</h3>
          <ul>
            <li>
              <Link to="/admin/users">🧑‍💼 Manage users</Link>
            </li>
            <li>
              <Link to="/admin/skills">🛠 Skills</Link>
            </li>
            <li>
              <Link to="/admin/technologies">⚙ Technologies</Link>
            </li>
            <li>
              <Link to="/admin/courses">🎓 Courses</Link>
            </li>
          </ul>
        </>
      )}

      <hr />
      <button onClick={logout}>Logout</button>
    </div>
  );
};

export default Dashboard;
