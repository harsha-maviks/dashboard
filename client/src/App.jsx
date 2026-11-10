import React, { useState, useEffect } from 'react';

const stages = [
  { key: 'backlog', label: 'Backlog', color: 'text-blue-400' },
  { key: 'in_progress', label: 'In Progress', color: 'text-amber-400' },
  { key: 'in_review', label: 'In Review', color: 'text-purple-400' },
  { key: 'ready', label: 'Ready', color: 'text-cyan-400' },
  { key: 'blockers', label: 'Blockers', color: 'text-red-400' },
  { key: 'completed', label: 'Completed / Done', color: 'text-green-400' },
];

export default function App() {
  const [issues, setIssues] = useState([]);
  const [search, setSearch] = useState('');
  const [title, setTitle] = useState('');
  const [assignee, setAssignee] = useState('');
  const [status, setStatus] = useState('backlog');
  const [isModalOpen, setIsModalOpen] = useState(false);

  const fetchIssues = async () => {
    try {
      const res = await fetch('http://localhost:3000/issues');
      const data = await res.json();
      setIssues(data);
    } catch (err) {
      console.error('Error fetching issues:', err);
    }
  };

  useEffect(() => {
    fetchIssues();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    const newIssue = {
      id: String(Date.now()),
      title,
      assignee: assignee || 'Unassigned',
      status,
    };

    const res = await fetch('http://localhost:3000/issues', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newIssue),
    });

    if (res.ok) {
      setTitle('');
      setAssignee('');
      setStatus('backlog');
      setIsModalOpen(false);
      fetchIssues();
    }
  };

  const updateStatus = async (id, newStatus) => {
    await fetch(`http://localhost:3000/issues/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: newStatus }),
    });
    fetchIssues();
  };

  const filteredIssues = issues.filter(
    (issue) =>
      issue.title?.toLowerCase().includes(search.toLowerCase()) ||
      issue.assignee?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="bg-[#0d1117] text-[#c9d1d9] min-h-screen font-sans">
      {/* Header */}
      <header className="border-b border-[#30363d] bg-[#161b22] px-6 py-4 sticky top-0 z-30 flex justify-between items-center shadow-sm">
        <h1 className="font-bold text-base flex items-center gap-2">📊 GitHub 6-Stage Project Board</h1>
        <button
          onClick={() => setIsModalOpen(true)}
          className="bg-[#238636] hover:bg-green-600 text-white text-xs font-semibold px-4 py-2 rounded-md transition"
        >
          + New Issue
        </button>
      </header>

      {/* Search Bar */}
      <div className="max-w-[105rem] mx-auto px-4 pt-6 pb-2">
        <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-3 flex items-center gap-3">
          <input
            type="text"
            placeholder="Filter issues by title or assignee..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-[#0d1117] border border-[#30363d] rounded-md px-3 py-1.5 text-xs text-white focus:outline-none focus:border-blue-500"
          />
          <button
            onClick={() => setSearch('')}
            className="px-3 py-1.5 text-xs bg-[#21262d] border border-[#30363d] rounded-md hover:bg-[#30363d] text-[#8b949e] hover:text-white"
          >
            Clear
          </button>
        </div>
      </div>

      {/* Kanban Board 6-Column Grid */}
      <main className="max-w-[105rem] mx-auto px-4 py-4 grid grid-cols-1 md:grid-cols-6 gap-4 overflow-x-auto">
        {stages.map((stage) => {
          const columnIssues = filteredIssues.filter(
            (i) => (i.status || 'backlog') === stage.key
          );

          return (
            <div key={stage.key} className="bg-[#161b22] border border-[#30363d] rounded-lg p-3 flex flex-col">
              <div className="flex justify-between items-center mb-3 border-b border-[#30363d] pb-2">
                <h3 className={`font-semibold text-xs flex items-center gap-1.5 ${stage.color}`}>
                  {stage.label}
                </h3>
                <span className="text-[10px] bg-[#21262d] px-2 py-0.5 rounded-full border border-[#30363d] font-mono">
                  {columnIssues.length}
                </span>
              </div>

              <div className="space-y-2.5 flex-1 min-h-[300px]">
                {columnIssues.length === 0 ? (
                  <div className="text-[11px] text-[#8b949e] text-center py-10 border border-dashed border-[#30363d] rounded">
                    No issues
                  </div>
                ) : (
                  columnIssues.map((issue) => (
                    <div
                      key={issue.id}
                      className="bg-[#21262d] border border-[#30363d] rounded p-2.5 text-xs space-y-2 shadow-sm"
                    >
                      <div className="font-semibold text-white">{issue.title}</div>
                      <div className="flex justify-between items-center text-[#8b949e] pt-1 border-t border-[#30363d]/50 text-[11px]">
                        <span>👤 {issue.assignee}</span>
                        <select
                          value={issue.status || 'backlog'}
                          onChange={(e) => updateStatus(issue.id, e.target.value)}
                          className="bg-[#0d1117] border border-[#30363d] rounded px-1 py-0.5 text-[10px] text-white focus:outline-none"
                        >
                          {stages.map((s) => (
                            <option key={s.key} value={s.key}>
                              {s.label}
                            </option>
                          ))}
                        </select>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </main>

      {/* Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 bg-black/75 z-50 flex items-center justify-center p-4">
          <div className="bg-[#161b22] border border-[#30363d] rounded-xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex justify-between items-center border-b border-[#30363d] pb-3">
              <h3 className="text-sm font-semibold text-white">Create New Issue</h3>
              <button onClick={() => setIsModalOpen(false)} className="text-[#8b949e] hover:text-white">✕</button>
            </div>
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-[11px] text-[#8b949e] mb-1">Issue Title *</label>
                <input
                  type="text"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Fix login issue"
                  className="w-full bg-[#0d1117] border border-[#30363d] rounded px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-[11px] text-[#8b949e] mb-1">Assignee</label>
                <input
                  type="text"
                  value={assignee}
                  onChange={(e) => setAssignee(e.target.value)}
                  placeholder="e.g. Harsha"
                  className="w-full bg-[#0d1117] border border-[#30363d] rounded px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-[11px] text-[#8b949e] mb-1">Stage</label>
                <select
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                  className="w-full bg-[#0d1117] border border-[#30363d] rounded px-3 py-2 text-xs text-white focus:outline-none"
                >
                  {stages.map((s) => (
                    <option key={s.key} value={s.key}>
                      {s.label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex justify-end gap-2 pt-2 border-t border-[#30363d]">
                <button
                  type="button"
                  onClick={() => setIsModalOpen(false)}
                  className="px-3 py-1.5 text-xs bg-[#21262d] border border-[#30363d] rounded hover:bg-[#30363d]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-3 py-1.5 text-xs bg-[#238636] text-white rounded font-medium hover:bg-green-600"
                >
                  Save Issue
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}