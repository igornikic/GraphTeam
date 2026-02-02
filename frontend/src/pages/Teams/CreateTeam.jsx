import { useState, useEffect } from "react";
import axios from "../../api/axios";

const CreateTeam = ({ onCreated, setShowCreate }) => {
  const [teamName, setTeamName] = useState("");
  const [projectTitle, setProjectTitle] = useState("");
  const [description, setDescription] = useState("");
  const [minSize, setMinSize] = useState(2);
  const [maxSize, setMaxSize] = useState(5);
  const [courseCode, setCourseCode] = useState("");

  const [technologies, setTechnologies] = useState([""]);
  const [reqSkills, setReqSkills] = useState([{ name: "", min_level: 1 }]);
  const [userCourses, setUserCourses] = useState([]);
  const [availableTechs, setAvailableTechs] = useState([]);
  const [availableSkills, setAvailableSkills] = useState([]);

  useEffect(() => {
    let cancelled = false;

    const fetchData = async () => {
      try {
        const coursesRes = await axios.get("/courses/my");
        if (!cancelled) setUserCourses(coursesRes.data);

        const techRes = await axios.get("/technologies/");
        if (!cancelled) setAvailableTechs(techRes.data);

        const skillsRes = await axios.get("/skills/");
        if (!cancelled) setAvailableSkills(skillsRes.data);
      } catch (err) {
        console.error(err);
      }
    };

    fetchData();
    return () => {
      cancelled = true;
    };
  }, []);

  const createTeam = async (e) => {
    e.preventDefault();

    const filteredTechs = technologies.filter((t) => t.trim() !== "");
    const filteredSkills = reqSkills
      .filter((s) => s.name.trim() !== "")
      .map((s) => ({ name: s.name, min_level: Number(s.min_level) }));

    if (filteredTechs.length === 0) {
      alert("Please select at least one technology.");
      return;
    }

    if (filteredSkills.length === 0) {
      alert("Please select at least one required skill.");
      return;
    }

    try {
      await axios.post("/teams/", {
        team_name: teamName,
        project_title: projectTitle,
        description,
        min_size: Number(minSize),
        max_size: Number(maxSize),
        course_code: courseCode,
        technologies: filteredTechs,
        required_skills: filteredSkills,
      });

      await onCreated();
      setShowCreate(false);

      // reset forme
      setTeamName("");
      setProjectTitle("");
      setDescription("");
      setMinSize(2);
      setMaxSize(5);
      setCourseCode("");
      setTechnologies([""]);
      setReqSkills([{ name: "", min_level: 1 }]);
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || "Error creating team");
    }
  };

  const handleTechChange = (index, value) => {
    const newTechs = [...technologies];
    newTechs[index] = value;
    setTechnologies(newTechs);
  };

  const addTechField = () => setTechnologies([...technologies, ""]);

  const handleSkillChange = (index, field, value) => {
    const newSkills = [...reqSkills];
    newSkills[index][field] = field === "min_level" ? Number(value) : value;
    setReqSkills(newSkills);
  };

  const addSkillField = () =>
    setReqSkills([...reqSkills, { name: "", min_level: 1 }]);

  return (
    <form
      onSubmit={createTeam}
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "8px",
        maxWidth: 400,
        marginTop: 16,
      }}
    >
      <input
        placeholder="Team Name"
        value={teamName}
        onChange={(e) => setTeamName(e.target.value)}
        required
      />
      <input
        placeholder="Project Title"
        value={projectTitle}
        onChange={(e) => setProjectTitle(e.target.value)}
        required
      />
      <textarea
        placeholder="Description"
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />

      <input
        type="number"
        placeholder="Min Size"
        value={minSize}
        onChange={(e) => setMinSize(e.target.value)}
        min="1"
      />
      <input
        type="number"
        placeholder="Max Size"
        value={maxSize}
        onChange={(e) => setMaxSize(e.target.value)}
        min={minSize}
      />

      <select
        value={courseCode}
        onChange={(e) => setCourseCode(e.target.value)}
        required
      >
        <option value="">Select Course</option>
        {userCourses.map((c) => (
          <option key={c.code} value={c.code}>
            {c.name} ({c.code})
          </option>
        ))}
      </select>

      {/* Technologies */}
      <h4>Technologies</h4>
      {technologies.map((tech, i) => (
        <select
          key={i}
          value={tech}
          onChange={(e) => handleTechChange(i, e.target.value)}
        >
          <option value="">Select Technology</option>
          {availableTechs.map((t) => (
            <option key={t.name} value={t.name}>
              {t.name}
            </option>
          ))}
        </select>
      ))}
      <button type="button" onClick={addTechField}>
        + Add Technology
      </button>

      {/* Required Skills */}
      <h4>Required Skills</h4>
      {reqSkills.map((s, i) => (
        <div key={i} style={{ display: "flex", gap: "8px" }}>
          <select
            value={s.name}
            onChange={(e) => handleSkillChange(i, "name", e.target.value)}
          >
            <option value="">Select Skill</option>
            {availableSkills.map((sk) => (
              <option key={sk.name} value={sk.name}>
                {sk.name}
              </option>
            ))}
          </select>
          <input
            type="number"
            min="1"
            max="5"
            placeholder="Min Level"
            value={s.min_level}
            onChange={(e) => handleSkillChange(i, "min_level", e.target.value)}
          />
        </div>
      ))}
      <button type="button" onClick={addSkillField}>
        + Add Skill
      </button>

      <button type="submit" style={{ marginTop: "12px" }}>
        Create Team
      </button>
    </form>
  );
};

export default CreateTeam;
