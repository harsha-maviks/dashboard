const express = require('express');
const cors = require('cors');

const app = express();
const PORT = 3000;

app.use(cors());
app.use(express.json());

// Mock GitHub Dashboard Data
app.get('/api/github/dashboard', (req, res) => {
  res.json({
    user: {
      name: "Harsha Maviks",
      username: "harsha-maviks",
      avatar: "https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png"
    },
    repositories: [
      { id: 1, name: "project-tracker", private: true, lang: "JavaScript" },
      { id: 2, name: "scrum-form", private: false, lang: "React" },
      { id: 3, name: "portfolio-v2", private: false, lang: "HTML/CSS" },
      { id: 4, name: "node-rest-api", private: true, lang: "Node.js" }
    ],
    feed: [
      { id: 1, type: "push", repo: "harsha-maviks/project-tracker", message: "Update server.js REST API routes", time: "2 hours ago" },
      { id: 2, type: "create", repo: "harsha-maviks/scrum-form", message: "Created repository main branch", time: "5 hours ago" },
      { id: 3, type: "star", repo: "facebook/react", message: "Starred repository", time: "1 day ago" }
    ],
    issuesAssigned: [
      { id: 101, title: "Fix module not found error in backend", repo: "harsha-maviks/project-tracker" },
      { id: 102, title: "Add drag and drop functionality", repo: "harsha-maviks/project-tracker" }
    ]
  });
});

app.listen(PORT, () => {
  console.log(`✅ GitHub Dashboard Backend running at http://localhost:${PORT}`);
});