import { useEffect, useState, useCallback } from "react";
import axios from "../../api/axios";

const AdminCourses = () => {
  const [courses, setCourses] = useState([]);
  const [code, setCode] = useState("");
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);

  const loadCourses = useCallback(async () => {
    try {
      const res = await axios.get("/courses");
      setCourses(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadCourses();
  }, [loadCourses]);

  const createCourse = async (e) => {
    e.preventDefault();
    try {
      await axios.post("/admin/courses", { code, name });
      setCode("");
      setName("");
      loadCourses();
    } catch (err) {
      console.error(err);
    }
  };

  const deleteCourse = async (courseCode) => {
    if (!window.confirm("Delete course?")) return;
    try {
      const res = await axios.delete(`/admin/courses/${courseCode}`);
      const data = res.data;
      loadCourses();
      alert(data.detail);
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) return <p>Loading courses...</p>;

  return (
    <div style={{ padding: 20 }}>
      <h1>Manage Courses</h1>

      <form onSubmit={createCourse}>
        <input
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="Course code"
          required
        />
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Course name"
          required
        />
        <button type="submit">Add</button>
      </form>

      <ul>
        {courses.map((c) => (
          <li key={c.code}>
            {c.code} - {c.name}{" "}
            <button onClick={() => deleteCourse(c.code)}>❌</button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default AdminCourses;
