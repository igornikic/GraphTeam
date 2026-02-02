import { useEffect, useState } from "react";
import { connection } from "../api/test";

export default function Home() {
  const [status, setStatus] = useState("");

  useEffect(() => {
    connection().then(data => setStatus(data.status));
  }, []);

  return (
    <div>
      <p>Backend status: {status}</p>
    </div>
  );
}
