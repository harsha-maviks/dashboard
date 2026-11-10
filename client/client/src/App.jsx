import React, { useState, useEffect } from 'react';

const stages = [
  { key: 'backlog', label: 'Backlog', icon: '📋', desc: "item hasn't been started" },
  { key: 'ready', label: 'Ready', icon: '○', desc: 'This is ready to be picked up' },
  { key: 'inprogress', label: 'In progress', icon: '⏳',  desc: 'This is actively being worked on' },
  { key: 'inreview', label: 'In review', icon: '👀',  desc: 'This item is in review' },
  { key: 'completed', label: 'Completed', icon: '✓',  desc: 'This item is completed' },
  { key: 'blockers', label: 'Blockers', icon: '🛑',  desc: 'Blocked items' },
  { key: 'done', label: 'Done', icon: '✅',  desc: 'This has been completed' },
];

export default function App() {
  const [issues, setIssues] = useState([]);
  const [search, setSearch] = useState('');
  const [activeTab, setActiveTab] = useState('Backlog');
  const [addingColumn, setAddingColumn] = useState(null);
  const [newItemTitle, setNewItemTitle] = useState('');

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

  const handleQuickAdd = async (statusKey) => {
    if (!newItemTitle.trim()) return;
    const newIssue = {
      id: String(Date.now()),
      title: newItemTitle,
      assignee: 'harsha-maviks',
      status: statusKey,
    };

    const res = await fetch('http://localhost:3000/issues', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newIssue),
    });

    if (res.ok) {
      setNewItemTitle('');
      setAddingColumn(null);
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
    <div className="bg-[#f6f8fa] text-[#24292e] min-h-screen font-sans">
      {/* GitHub Top Header */}
      <header className="bg-white border-b border-[#e1e4e8] px-6 py-3 flex justify-between items-center text-xs">
        <div className="flex items-center gap-2 text-[#586069]">
          <span className="text-black font-semibold">🐙 harsha-maviks</span>
          <span>/</span>
          <span>Projects</span>
          <span>/</span>
          <span className="font-semibold text-black bg-[#eaeef2] px-2 py-0.5 rounded border border-[#d1d5da]">github dashboard 🔒</span>
        </div>
        <div className="flex items-center gap-2">
          <button className="bg-[#fafbfc] border border-[#d1d5da] hover:bg-[#f3f4f6] px-3 py-1 rounded-md font-medium">Add status update</button>
          <button className="bg-[#2ea44f] hover:bg-[#2c974b] text-white font-medium px-3 py-1 rounded-md">Feedback</button>
        </div>
      </header>

      {/* Project Title and Tabs Bar */}
      <div className="bg-white border-b border-[#e1e4e8] px-6 py-3">
        <h1 className="text-xl font-semibold text-[#24292e] mb-3">📁 github dashboard</h1>
        
        <div className="flex items-center gap-1 overflow-x-auto text-xs">
          {['Backlog', 'Priority board', 'Team items', 'Roadmap', 'My items'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-3 py-1.5 rounded-md font-medium transition-colors ${
                activeTab === tab 
                  ? 'bg-[#eaeef2] text-black font-semibold' 
                  : 'text-[#586069] hover:bg-[#f1f3f5]'
              }`}
            >
              {tab === 'Backlog' && '📋 '}
              {tab === 'Priority board' && '📊 '}
              {tab === 'Team items' && '👥 '}
              {tab === 'Roadmap' && '🗺️ '}
              {tab === 'My items' && '👤 '}
              {tab}
            </button>
          ))}
          <button className="px-3 py-1.5 text-[#586069] font-medium hover:text-black">+ New view</button>
        </div>
      </div>

      {/* Search / Filter Bar */}
      <div className="max-w-[100rem] mx-auto px-6 pt-4 pb-2">
        <div className="bg-white border border-[#d1d5da] rounded-md px-3 py-2 flex items-center gap-3 shadow-xs">
          <span className="text-[#586069]">🔍</span>
          <input
            type="text"
            placeholder="Filter by keyword or by field"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-transparent text-xs text-[#24292e] focus:outline-none"
          />
          <button className="border border-[#d1d5da] bg-[#fafbfc] px-2.5 py-1 rounded text-xs font-medium text-[#24292e]">View ⚙️</button>
        </div>
      </div>

      {/* 7-Column Kanban Grid */}
      <main className="max-w-[100rem] mx-auto px-6 py-3 grid grid-cols-7 gap-3 items-start overflow-x-auto">
        {stages.map((stage) => {
          const columnIssues = filteredIssues.filter(
            (i) => (i.status || 'backlog') === stage.key
          );

          return (
            <div key={stage.key} className="bg-[#f1f3f5] border border-[#d1d5da] rounded-lg p-3 flex flex-col min-h-[600px] shadow-xs">
              {/* Column Header */}
              <div className="flex justify-between items-center mb-3 pb-2 border-b border-[#e1e4e8]">
                <div className="flex items-center gap-1.5 overflow-hidden">
                  <span className="text-sm">{stage.icon}</span>
                  <span className="font-semibold text-xs text-[#24292e]">{stage.label}</span>
                  <span className="text-[10px] text-[#586069] bg-[#e1e4e8] px-1.5 py-0.2 rounded-full font-mono">
                    {columnIssues.length}
                  </span>
                </div>
                <div className="flex items-center gap-1 text-[#586069]">
                  <span className="text-[10px] border border-[#d1d5da] bg-white px-1.5 py-0.5 rounded font-mono">
                    Estimate: {stage.estimate}
                  </span>
                  <button className="hover:text-black font-bold px-1">⋯</button>
                  <button 
                    onClick={() => setAddingColumn(addingColumn === stage.key ? null : stage.key)}
                    className="hover:text-black font-bold text-sm px-1"
                  >
                    +
                  </button>
                </div>
              </div>

              {/* Cards & Add Section */}
              <div className="space-y-2 flex-1">
                {addingColumn === stage.key && (
                  <div className="bg-white border border-[#0366d6] rounded-md p-2 space-y-2 shadow-sm">
                    <input
                      type="text"
                      autoFocus
                      placeholder="Type title..."
                      value={newItemTitle}
                      onChange={(e) => setNewItemTitle(e.target.value)}
                      onKeyDown={(e) => e.key === 'Enter' && handleQuickAdd(stage.key)}
                      className="w-full border border-[#d1d5da] rounded px-2 py-1 text-xs focus:outline-none"
                    />
                    <div className="flex justify-end gap-1">
                      <button 
                        onClick={() => setAddingColumn(null)}
                        className="px-2 py-0.5 text-[10px] bg-[#fafbfc] border border-[#d1d5da] rounded"
                      >
                        Cancel
                      </button>
                      <button 
                        onClick={() => handleQuickAdd(stage.key)}
                        className="px-2 py-0.5 text-[10px] bg-[#2ea44f] text-white rounded font-medium"
                      >
                        Add
                      </button>
                    </div>
                  </div>
                )}

                {columnIssues.length === 0 && !addingColumn && (
                  <div className="text-[11px] text-[#586069] py-6 px-1">
                    {stage.desc}
                  </div>
                )}

                {columnIssues.map((issue) => (
                  <div key={issue.id} className="bg-white border border-[#d1d5da] rounded-md p-2.5 text-xs space-y-2 shadow-xs">
                    <div className="font-medium text-[#24292e]">{issue.title}</div>
                    <div className="flex flex-col gap-1.5 pt-2 border-t border-[#eaeef2] text-[10px] text-[#586069]">
                      <span className="bg-[#f1f8ff] text-[#005cc5] px-1.5 py-0.5 rounded border border-[#c8e1ff] truncate">
                        👤 {issue.assignee || 'Unassigned'}
                      </span>
                      <select
                        value={issue.status || 'backlog'}
                        onChange={(e) => updateStatus(issue.id, e.target.value)}
                        className="bg-[#fafbfc] border border-[#d1d5da] rounded px-1 py-0.5 text-[10px] text-[#24292e]"
                      >
                        {stages.map((s) => (
                          <option key={s.key} value={s.key}>{s.label}</option>
                        ))}
                      </select>
                    </div>
                  </div>
                ))}

                {addingColumn !== stage.key && (
                  <button
                    onClick={() => setAddingColumn(stage.key)}
                    className="w-full text-left text-xs text-[#586069] hover:text-[#0366d6] py-1 px-1.5 rounded hover:bg-[#e1e4e8]/50 flex items-center gap-1 mt-2"
                  >
                    <span>+</span> Add item
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </main>
    </div>
  );
}