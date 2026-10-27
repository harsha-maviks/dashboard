import { useState } from "react";
import "./App.css";

function App() {
  const [fullname, setfullname] = useState("");
  const [email, setemail] = useState("");
  const [role, setrole] = useState("developer");
  const [alerts, setalerts] = useState(true);

  const [nameerror, setnameerror] = useState("");
  const [emailerror, setemailerror] = useState("");
  const [message, setmessage] = useState("");

  function Handlesubmit(Event) {
    Event.preventDefault();
    setnameerror("");
    setemailerror("");
    setmessage("");

    let isvalid = true;

    if (fullname === "") {
      setnameerror("Enter your fullname");
      isvalid = false;
    }

    if (email.includes("@") === false) {
      setemailerror("Enter your email");
      isvalid = false;
    }

    if (isvalid === false) {
      return;
    }

    console.log("Name:", fullname);
    console.log("Email:", email);
    console.log("Role:", role);
    console.log("Alerts:", alerts);

    setmessage(fullname + " registered as " + role);

    setfullname("");
    setemail("");
    setrole("developer");
    setalerts(true);
  }

  function handleReset() {
    setfullname("");
    setemail("");
    setrole("developer");
    setalerts(true);
    setnameerror("");
    setemailerror("");
    setmessage("");
  }

  return (
    <div className="card">
      <h1>Join Scrum Workspace</h1>

      <form onSubmit={Handlesubmit}>
        <div className="field">
          <label className="title">Full Name</label>
          <input
            type="text"
            placeholder="e.g. harsha"
            value={fullname}
            onChange={(e) => setfullname(e.target.value)}
          />
          <p className="error">{nameerror}</p>
        </div>

        <div className="field">
          <label className="title">Email Address</label>
          <input
            type="text"
            placeholder="harsha@gmail.com"
            value={email}
            onChange={(e) => setemail(e.target.value)}
          />
          <p className="error">{emailerror}</p>
        </div>

        <div className="field">
          <label className="title">Scrum Role</label>
          <select value={role} onChange={(e) => setrole(e.target.value)}>
            <option value="developer">developer</option>
            <option value="scrum master">scrum master</option>
            <option value="product owner">product owner</option>
            <option value="tester">tester</option>
          </select>
        </div>

        <div className="checkbox">
          <input
            type="checkbox"
            checked={alerts}
            onChange={(e) => setalerts(e.target.checked)}
          />
          <label>Email alerts for daily standups</label>
        </div>

        <div className="actions">
          <button type="submit" className="primary">
            Register User
          </button>
          <button type="button" className="secondary" onClick={handleReset}>
            Reset
          </button>
        </div>
      </form>

      <p className="success">{message}</p>
    </div>
  );
}

export default App;