import React from 'react';

export default function RightSidebar() {
  return (
    <aside className="w-72 space-y-6">
      <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 space-y-3">
        <h3 className="font-semibold text-xs text-white uppercase tracking-wider">Latest Changes</h3>
        <ul className="space-y-3 text-xs">
          <li>
            <p className="text-gray-500 text-[11px]">2 hours ago</p>
            <p className="text-white hover:text-[#58a6ff] cursor-pointer">GitHub Copilot extension update brings faster multi-file suggestions</p>
          </li>
          <li>
            <p className="text-gray-500 text-[11px]">Yesterday</p>
            <p className="text-white hover:text-[#58a6ff] cursor-pointer">Actions runner image updates for Windows Server 2025</p>
          </li>
          <li>
            <p className="text-gray-500 text-[11px]">3 days ago</p>
            <p className="text-white hover:text-[#58a6ff] cursor-pointer">Enhanced secret scanning coverage for Docker environment files</p>
          </li>
        </ul>
      </div>

      <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 space-y-3">
        <h3 className="font-semibold text-xs text-white uppercase tracking-wider">Explore Repositories</h3>
        <div className="space-y-3 text-xs">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-[#58a6ff] font-medium hover:underline cursor-pointer">docker/cli</p>
              <p className="text-gray-400 text-[11px]">The official Docker CLI tool build source code.</p>
            </div>
            <button className="border border-[#30363d] text-gray-400 hover:text-white px-2 py-1 rounded text-[11px]">★ Star</button>
          </div>
          <div className="flex justify-between items-start">
            <div>
              <p className="text-[#58a6ff] font-medium hover:underline cursor-pointer">nginx/nginx</p>
              <p className="text-gray-400 text-[11px]">Official mirror of NGINX core web server...</p>
            </div>
            <button className="border border-[#30363d] text-gray-400 hover:text-white px-2 py-1 rounded text-[11px]">★ Star</button>
          </div>
        </div>
      </div>
    </aside>
  );
}