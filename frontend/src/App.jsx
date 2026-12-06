import GitHubRuns from "./GitHubRuns";
import { useEffect, useState } from "react";
import {
  ShieldCheck, ShieldAlert, ScanSearch,
  Bug, Play, RefreshCw, Download, History
} from "lucide-react";

const API = "http://127.0.0.1:8000";

async function request(path, options) {
  const response = await fetch(API + path, options);
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  return response.json();
}

function App() {
  const [stats, setStats] = useState({});
  const [reports, setReports] = useState([]);
  const [report, setReport] = useState(null);
  const [target, setTarget] = useState("demo");
  const [loading, setLoading] = useState(false);
  const [online, setOnline] = useState(false);
  const [error, setError] = useState("");

  async function refresh() {
    try {
      const [statistics, history] = await Promise.all([
        request("/api/stats"),
        request("/api/reports"),
      ]);

      setStats(statistics);
      setReports(history);
      setOnline(true);
    } catch {
      setOnline(false);
      setError("Backend серверіне қосылу мүмкін болмады");
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function runScan() {
    setLoading(true);
    setError("");

    try {
      const data = await request("/api/scan", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ target }),
      });

      setReport(data);
      await refresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function openReport(id) {
    setError("");

    try {
      setReport(await request(`/api/reports/${id}`));
    } catch (err) {
      setError(err.message);
    }
  }

  function downloadReport() {
    const blob = new Blob(
      [JSON.stringify(report, null, 2)],
      { type: "application/json" }
    );

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = `codeguard-report-${report.id}.json`;
    link.click();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  const cards = [
    ["Total scans", stats.total_scans, ScanSearch, "blue"],
    ["Passed", stats.passed, ShieldCheck, "green"],
    ["Failed", stats.failed, ShieldAlert, "red"],
    ["Findings", stats.total_findings, Bug, "yellow"],
  ];

  const rate = stats.success_rate ?? 0;
  const total = stats.total_scans || 0;
  const passedPercent = total ? stats.passed / total * 100 : 0;
  const failedPercent = total ? stats.failed / total * 100 : 0;

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <ShieldCheck size={36} />
          <div>
            <strong>CodeGuard CI</strong>
            <small>SECURITY PLATFORM</small>
          </div>
        </div>

        <nav>
          <a href="#dashboard"><ScanSearch /> Dashboard</a>
          <a href="#scanner"><ShieldCheck /> Static Analysis</a>
          <a href="#results"><Bug /> Findings</a>
          <a href="#history"><History /> Scan History</a>
          <a href="#github">GitHub CI/CD</a>
        </nav>

        <div className="sidebar-bottom">
          Project No. 29<br />
          Version 1.0
        </div>
      </aside>

      <main id="dashboard">
        <header>
          <div>
            <p className="eyebrow">CI/CD SECURITY SYSTEM</p>
            <h1>Security Dashboard</h1>
            <p>Automated static code analysis</p>
          </div>

          <span className={online ? "green" : "red"}>
            ● API {online ? "Online" : "Offline"}
          </span>
        </header>

        {error && <div className="error">{error}</div>}

        <div className="stats-grid">
          {cards.map(([name, value, Icon, color]) => (
            <div className="card" key={name}>
              <div className="card-heading">
                <span>{name}</span>
                <Icon className={color} />
              </div>
              <h2 className={color}>{value ?? "—"}</h2>
            </div>
          ))}
        </div>

        <div className="two-columns">
          <section className="card" id="scanner">
            <h3>Run static analysis</h3>
            <p>Select source code to analyze.</p>

            <select
              value={target}
              disabled={loading}
              onChange={(e) => setTarget(e.target.value)}
            >
              <option value="demo">All demo files</option>
              <option value="demo/safe_code.py">
                Safe code
              </option>
              <option value="demo/vulnerable_code.py">
                Vulnerable code
              </option>
            </select>

            <button onClick={runScan} disabled={loading}>
              <Play size={18} />
              {loading ? "Analyzing..." : "Start Analysis"}
            </button>

            <div className="tool-list">
              <span>Ruff</span>
              <span>Bandit</span>
              <span>Semgrep</span>
            </div>
          </section>

          <section className="card">
            <h3>Scan performance</h3>

            <div className="chart-row">
              <div className="donut" style={{
                background: `conic-gradient(
                  #22c55e 0% ${passedPercent}%,
                  #ef4444 ${passedPercent}% ${passedPercent + failedPercent}%,
                  #64748b ${passedPercent + failedPercent}% 100%
                )`
              }}>
                <div>
                  <strong>{rate}%</strong>
                  <small>Pass rate</small>
                </div>
              </div>

              <div className="legend">
                <p className="green">● Passed: {stats.passed ?? 0}</p>
                <p className="red">● Failed: {stats.failed ?? 0}</p>
                <p>● Errors: {stats.errors ?? 0}</p>
              </div>
            </div>
          </section>
        </div>

        <section className="card" id="results">
          <div className="card-heading">
            <h3>Analysis results</h3>
            {report && (
              <button className="secondary" onClick={downloadReport}>
                <Download size={16} /> JSON
              </button>
            )}
          </div>

          {!report ? (
            <p>Start analysis or select a report from history.</p>
          ) : (
            <>
              <div className="result-header">
                <span>Quality Gate</span>
                <strong className={
                  report.status === "PASSED" ? "green" : "red"
                }>{report.status}</strong>
                <span>{report.total_findings} findings</span>
              </div>

              {report.tools.map((tool) => (
                <div className="tool-result" key={tool.tool}>
                  <div className="card-heading">
                    <h3>{tool.tool.toUpperCase()}</h3>
                    <span className={
                      tool.status === "passed" ? "green" : "red"
                    }>
                      {tool.status.toUpperCase()} · {tool.count}
                    </span>
                  </div>

                  {tool.error && <p className="red">{tool.error}</p>}

                  {tool.findings.map((finding, index) => (
                    <div className="finding" key={index}>
                      <strong>
                        {finding.code ||
                         finding.test_id ||
                         finding.check_id}
                      </strong>
                      <p>
                        {finding.message ||
                         finding.issue_text ||
                         finding.extra?.message}
                      </p>
                      <small>
                        {finding.filename || finding.path}
                      </small>
                      <small>
                        Line: {finding.location?.row ||
                               finding.line_number ||
                               finding.start?.line || "—"}
                      </small>
                    </div>
                  ))}
                </div>
              ))}
            </>
          )}
        </section>

        <section className="card" id="history">
          <div className="card-heading">
            <h3>Scan history</h3>
            <button className="secondary" onClick={() => {
              setError("");
              refresh();
            }}>
              <RefreshCw size={16} /> Refresh
            </button>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Target</th>
                  <th>Status</th>
                  <th>Findings</th>
                  <th>Date</th>
                  <th>Report</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((item) => (
                  <tr key={item.id}>
                    <td>#{item.id}</td>
                    <td>{item.target}</td>
                    <td className={
                      item.status === "PASSED" ? "green" : "red"
                    }>{item.status}</td>
                    <td>{item.total_findings}</td>
                    <td>{new Date(item.timestamp).toLocaleString()}</td>
                    <td>
                      <button className="secondary"
                        disabled={loading}
                        onClick={() => openReport(item.id)}>
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
<GitHubRuns />
        <footer>CodeGuard CI — Automated Code Security</footer>
      </main>
    </div>
  );
}

export default App;
