import { useEffect, useState, useCallback } from "react";
import axios from "../../api/axios";
import { useAuth } from "../../auth/useAuth";

const Courses = () => {
  const { user } = useAuth();

  const [allCourses, setAllCourses] = useState([]);
  const [myCourses, setMyCourses] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadCourses = useCallback(async () => {
    try {
      setLoading(true);

      const all = await axios.get("/courses");
      let mine = [];

      if (user.role === "student") {
        const res = await axios.get("/users/me/courses");
        mine = res.data;
      }

      setAllCourses(all.data);
      setMyCourses(mine);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [user.role]);

  useEffect(() => {
    loadCourses();
  }, [loadCourses]);

  const isMyCourse = (code) => myCourses.some((c) => c.code === code);

  const enroll = async (code) => {
    try {
      await axios.post("/users/me/courses/enroll", {
        course_code: code,
      });
      loadCourses();
    } catch (err) {
      console.error(err);
    }
  };

  const leave = async (code) => {
    try {
      await axios.post("/users/me/courses/leave", {
        course_code: code,
      });
      loadCourses();
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) return <p>Loading courses...</p>;

  return (
    <div style={{ padding: 20 }}>
      <h1>Courses</h1>

      <ul>
        {allCourses.map((c) => (
          <li key={c.code} style={{ marginBottom: 8 }}>
            <strong>{c.name}</strong> ({c.code}){" "}
            {user.role === "student" && (
              <>
                {isMyCourse(c.code) ? (
                  <>
                    <span>✅ enrolled</span>{" "}
                    <button onClick={() => leave(c.code)}>Leave</button>
                  </>
                ) : (
                  <button onClick={() => enroll(c.code)}>Enroll</button>
                )}
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default Courses;
