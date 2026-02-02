import { useEffect, useState, useCallback } from "react";
import axios from "../../api/axios";
import { useAuth } from "../../auth/useAuth";

const Users = () => {
  const { user } = useAuth();
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadUsers = useCallback(async () => {
    if (user?.role !== "admin") return;

    try {
      const res = await axios.get("/admin/users/");
      setUsers(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  const deleteUser = async (id) => {
    if (!window.confirm("Delete user?")) return;

    try {
      await axios.delete(`/admin/users/${id}`);
      loadUsers();
      alert("User deleted");
    } catch (err) {
      console.error(err);
    }
  };

  const changeRole = async (id, role) => {
    try {
      await axios.patch(`/admin/users/${id}/role`, { role });
      loadUsers();
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) return <p>Loading users...</p>;

  return (
    <div style={{ padding: 20 }}>
      <h1>Users</h1>

      <ul>
        {users.map((u) => (
          <li key={u.id}>
            {u.name} ({u.role})
            <button onClick={() => deleteUser(u.id)}>❌</button>
            <button
              onClick={() =>
                changeRole(u.id, u.role === "admin" ? "student" : "admin")
              }
            >
              Toggle Role
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default Users;
