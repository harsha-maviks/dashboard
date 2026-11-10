import React from 'react';

export default function ActivityFeed() {
  const feedItems = [
    {
      user: 'harsha-dev',
      avatar: 'H',
      action: 'pushed 2 commits to',
      repo: 'harsha-dev/scrum-form',
      time: '20 minutes ago',
      detail: 'Updated multi-stage Dockerfile and optimized Nginx alpine configuration for port 8080.'
    },
    {
      user: 'harsha-dev',
      avatar: 'H',
      action: 'opened pull request #3 in',
      repo: 'harsha-dev/react-frontend',
      time: '2 hours ago',
      detail: 'Add containerization setup and .dockerignore build configuration.'
    },
    {
      user: 'naveen-lead',
      avatar: 'N',
      action: 'starred repository',
      repo: 'harsha-dev/scrum-form',
      time: '4 hours ago',
      detail: 'Great job containerizing the React app!'
    }
  ];

  return (
    <main className="flex-1 space-y-4">
      <div className="flex items-center justify-between border-b border-[#30363d] pb-3">
        <h1 className="text-xl font-bold text-white">Home</h1>
        <div className="flex bg-[#0d1117] border border-[#30363d] rounded-lg p-0.5 text-xs">
          <button className="bg-[#161b22] text-white px-3 py-1 rounded-md font-medium">All</button>
          <button className="text-gray-400 hover:text-white px-3 py-1">Commits</button>
          <button className="text-gray-400 hover:text-white px-3 py-1">Pull Requests</button>
        </div>
      </div>

      <div className="space-y-4">
        {feedItems.map((item, idx) => (
          <div key={idx} className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 space-y-3">
            <div className="flex items-center justify-between text-xs">
              <div className="flex items-center space-x-2">
                <div className="w-6 h-6 rounded-full bg-blue-600 flex items-center justify-center font-bold text-white text-xs">
                  {item.avatar}
                </div>
                <span className="font-bold text-white">{item.user}</span>
                <span className="text-gray-400">{item.action}</span>
                <span className="text-[#58a6ff] hover:underline font-medium">{item.repo}</span>
              </div>
              <span className="text-gray-500">{item.time}</span>
            </div>
            <div className="bg-[#0d1117] border border-[#30363d] p-3 rounded-md text-xs text-gray-300 font-mono">
              {item.detail}
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}