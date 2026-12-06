
import { useEffect, useState } from "react";
import {
  ScanSearch, RefreshCw, ExternalLink
} from "lucide-react";

export default function GitHubRuns() {
  const [runs, setRuns] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadRuns() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/github/runs"
      );

      if (!response.ok) {
        throw new Error("GitHub API unavailable");
      }

      const data = await response.json();
      setRuns(data.runs);
      setTotal(data.total_count);

    } catch {
      setError("GitHub нәтижелерін алу мүмкін болмады");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadRuns();
  }, []);

  const success = runs.filter(
    run => run.conclusion === "success"
  ).length;

  const failed = runs.filter(
    run => run.conclusion === "failure"
  ).length;

  return (
    <section className="card" id="github">
      <div className="card-heading">
        <h3>
          <ScanSearch size={20} /> GitHub CI/CD Pipeline
        </h3>

        <button
          className="secondary"
          onClick={loadRuns}
          disabled={loading}
        >
          <RefreshCw size={16} />
          {loading ? "Loading..." : "Refresh"}
        </button>
      </div>

      {error && <p className="red">{error}</p>}

      <div className="github-stats">
        <div>
          <small>Total workflows</small>
          <h2 className="blue">{total}</h2>
        </div>

        <div>
          <small>Recent successful</small>
          <h2 className="green">{success}</h2>
        </div>

        <div>
          <small>Recent failed</small>
          <h2 className="red">{failed}</h2>
        </div>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Run</th>
              <th>Workflow</th>
              <th>Branch</th>
              <th>Status</th>
              <th>Date</th>
              <th>GitHub</th>
            </tr>
          </thead>

          <tbody>
            {runs.map(run => (
              <tr key={run.id}>
                <td>#{run.number}</td>
                <td>{run.name}</td>
                <td>{run.branch}</td>

                <td className={
                  run.conclusion === "success"
                    ? "green"
                    : run.conclusion === "failure"
                    ? "red"
                    : "yellow"
                }>
                  {(run.conclusion ||
                    run.status).toUpperCase()}
                </td>

                <td>
                  {new Date(
                    run.created_at
                  ).toLocaleString()}
                </td>

                <td>
                  <a
                    className="github-link"
                    href={run.url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Details <ExternalLink size={14} />
                  </a>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
