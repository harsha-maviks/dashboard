import React from 'react';

export default function LeftSidebar() {
  const repos = [
    { name: 'harsha-dev/scrum-form', isPrivate: false },
    { name: 'harsha-dev/react-frontend', isPrivate: false },
    { name: 'harsha-dev/python-backend', isPrivate: true },
    { name: 'harsha-dev/portfolio', isPrivate: false }
  ];

  return (
    <aside className="w-64 space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="font-semibold text-xs text-white uppercase tracking-wider">Top Repositories</h2>
        <button className="bg-[#238636] hover:bg-[#2ea043] text-white text-xs px-2.5 py-1 rounded-md font-medium flex items-center gap-1">
          <span>📗</span> New
        </button>
      </div>
      <input
        type="text"
        placeholder="Find a repository..."
        className="w-full bg-[#0d1117] border border-[#30363d] rounded-md px-3 py-1 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
      />
      <ul className="space-y-2">
        {repos.map((repo, i) => (
          <li key={i} className="flex items-center justify-between text-xs hover:bg-[#161b22] p-1.5 rounded cursor-pointer">
            <span className="text-[#58a6ff] hover:underline font-medium">{repo.name}</span>
            {repo.isPrivate && (
              <span className="border border-[#30363d] text-[10px] text-gray-400 px-1.5 py-0.5 rounded-full">Private</span>
            )}
          </li>
        ))}
      </ul>
    </aside>
  );
}