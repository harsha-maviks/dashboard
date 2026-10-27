import {useState} from  "react";
import "./App.css";
function App(){
  const [fullname, setfullname]= useState("");
  const [email, setemail]= useState("");
  const [role, setrole]=useState("developer");
  const [alerts, setalerts]=useState(true);

  const[nameerror,setnameerror]=useState("");
  const[emailerror,setemailerror]=useState("");
  const [message,setmessage]=useState("");
  
}
function Handlesubmit(Event){
  Event.preventDefault();
  setnameerror("");
  setemailerror("");
  setmessage("");
  let isvalid = True;
  if (fullname===""){
    setnameerror("Enter your  fullname:");
    isvalid = False;
  }
  if (email.includes("@")=== False){
    setemailerror("enter your email");
    isvalid = False;
  }
  if (invalid === false){
  return false;
 }
 console.log("Name:", fullname);
 console.log("Email:", email);
 console.log("Role:", role);
 console.log("Alerts:", alerts);
setmessage(fullname + "register as" + role);
  
setfullname("");
setemail("");
setrole("developer");
setAlerts("True");

function handleReset(){
  setfullname("");
  setemail("");
  setrole("developer");
  setAlerts("True");
  setnameerror("");
  setemailerror("");
  setmessage("");
  

}
return (
  <div Classname="card">
    <h1>Scrum WorkSpace</h1>
    <form onsubmit={Handlesubmit}>
      <div classname="field">
        <label Classname="title">fullname</label>
        <input 
        type="text"
        placeholder="e.g harsha"
        value={fullname}
        onChange={(e)=> setfullname(e.target.value)}
        />
        <p classname="error">
          {nameerror}
        </p>
      </div>
      <div classname="field">
        <label classname="title">email</label>
        <input
         type="text"
         placeholder="harsha@gmail.com"
         value={email}
         onChange={(e)=>setemail(e.target.value)}
        />
        <p classname="error">{emailerror}</p>
      </div>
      <div classname="field">
        <label classname="title">Scrum Role</label>
        <select  value={role} onChange={(e)=>setRole(e.target.role)}>
          <option value="developer">developer</option>
          <option value="scrum master">scrum developer</option>
          <option value="product owner">product owner</option>
          <option value="tester">tester</option>
        </select>
      </div>
      <div>
        <input 
        type="checkbox"
        checked={alerts}
        onChange={(e)=>setAlerts(e.target.alerts)}
        />
        <label>email alerts</label>
      </div>
      <div>
        <button type = "submit" classname="primary">Register user</button>
        <button type="button" classname="secondary">reset</button>
      </div>
      </form>
      <p classname="success">{message}</p>
  </div>
);
}