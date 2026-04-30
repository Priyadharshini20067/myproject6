import React, { useState } from "react";
import "./App.css";

function App() {
  const [page, setPage] = useState("home");
  const [user, setUser] = useState(null);
  const [results, setResults] = useState([]);
  const [history, setHistory] = useState([]);

  const [auth, setAuth] = useState({
    name: "",
    email: "",
    password: ""
  });

  const [form, setForm] = useState({
    gender: "Both",
    preference: "Nature",
    state: "",
    adults: "",
    children: "",
    month: "5"
  });

  const [query, setQuery] = useState("");

  const [review, setReview] = useState({
    place: "",
    state: "",
    visitDate: "",
    experience: "",
    rating: 5
  });

  const preferences = [
    "Nature","Adventure","Historical",
    "Beaches","Spiritual","Mountains",
    "Desert","Wildlife","City Life","Backwaters"
  ];

  const states = [
    "Tamil Nadu","Kerala","Karnataka",
    "Goa","Rajasthan","Jammu & Kashmir"
  ];

  // ---------------- REGISTER ----------------
  const register = async () => {
    const res = await fetch("http://127.0.0.1:8000/register", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(auth)
    });

    const data = await res.json();

    if(res.ok){
      alert(data.message);
      setPage("login");
    } else {
      alert(data.detail);
    }
  };

  // ---------------- LOGIN ----------------
  const login = async () => {
    const res = await fetch("http://127.0.0.1:8000/login", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        email: auth.email,
        password: auth.password
      })
    });

    const data = await res.json();

    if(res.ok){
      setUser(data.user);
      setPage("choose");
    } else {
      alert(data.detail);
    }
  };

  // ---------------- CLASSIC ML ----------------
  const recommend = async () => {
    const res = await fetch("http://127.0.0.1:8000/recommend", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        email: user.email,
        ...form,
        adults: parseInt(form.adults),
        children: parseInt(form.children),
        month: parseInt(form.month)
      })
    });

    const data = await res.json();

if (!res.ok) {
  alert(data.detail);   // ✅ show backend error
  return;
}

setResults(data.recommendations);
setPage("results");
  };

  // ---------------- NLP ----------------
  const recommendNLP = async () => {
    const res = await fetch("http://127.0.0.1:8000/recommend-nlp", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        email: user.email,
        query: query,
        state: form.state,
         budget: form.budget  
      })
    });

    const data = await res.json();

if (!res.ok) {
  alert(data.detail);
  return;
}

setResults(data.recommendations);
setPage("results");
  };

  // ---------------- HISTORY ----------------
  const loadHistory = async () => {
    const res = await fetch(
      `http://127.0.0.1:8000/history/${user.email}`
    );

    const data = await res.json();
    setHistory(data.history);
    setPage("history");
  };

  // ---------------- REVIEW ----------------
  const saveReview = async () => {
    const res = await fetch("http://127.0.0.1:8000/review", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        name: user.name,
        email: user.email,
        preferences: form.preference,
        gender: form.gender,
        numberOfAdults: parseInt(form.adults || 0),
        numberOfChildren: parseInt(form.children || 0),
        ...review
      })
    });

    const data = await res.json();
    alert(data.message);
  };

  const logout = () => {
    setUser(null);
    setResults([]);
    setHistory([]);
    setPage("home");
  };

  return (
    <div className="app">
      <div className="overlay">
      <div className="top-bar">
  {user && (
    <>
      <button
        className="top-btn"
        onClick={() => setPage("choose")}
      >
        ⬅️ Back
      </button>

      <button
        className="top-btn logout"
        onClick={logout}
      >
          🚪 Logout
      </button>
    </>
  )}
</div>

        <div className="hero">
          <h1>✈️ Discover Your Dream Destination</h1>
          <p>Smart Travel Recommendation System</p>
        </div>

        {/* HOME */}
        {page==="home" && (
          <div className="glass-card">
            <button className="main-btn"
              onClick={()=>setPage("register")}>
              Register
            </button>

            <button className="main-btn"
              onClick={()=>setPage("login")}>
              Login
            </button>
          </div>
        )}

        {/* REGISTER */}
        {page==="register" && (
          <div className="glass-card">
            <h2>Register</h2>

            <input placeholder="Name"
              onChange={(e)=>setAuth({...auth,name:e.target.value})}/>

            <input placeholder="Email"
              onChange={(e)=>setAuth({...auth,email:e.target.value})}/>

            <input type="password" placeholder="Password"
              onChange={(e)=>setAuth({...auth,password:e.target.value})}/>

            <button className="main-btn" onClick={register}>
              Register
            </button>
          </div>
        )}

        {/* LOGIN */}
        {page==="login" && (
          <div className="glass-card">
            <h2>Login</h2>

            <input placeholder="Email"
              onChange={(e)=>setAuth({...auth,email:e.target.value})}/>

            <input type="password" placeholder="Password"
              onChange={(e)=>setAuth({...auth,password:e.target.value})}/>

            <button className="main-btn" onClick={login}>
              Login
            </button>
          </div>
        )}

        {/* CHOOSE OPTION AFTER LOGIN */}
        {page==="choose" && (
          <div className="glass-card">
            <h2>Welcome {user.name}</h2>

            <button className="main-btn"
              onClick={()=>setPage("classic")}>
              Give Details For Best Place
            </button>

            <button className="main-btn"
              onClick={()=>setPage("nlp")}>
              What You Like!
            </button>

            <button className="main-btn"
              onClick={loadHistory}>
              View History
            </button>

            <button className="main-btn"
              onClick={()=>setPage("review")}>
              Give Review
            </button>


          </div>
        )}

        {/* CLASSIC FORM */}
        {page==="classic" && (
          <div className="glass-card">
            <h2>Fill Details</h2>

            <select
              onChange={(e)=>setForm({...form,gender:e.target.value})}>
              <option>Both</option>
              <option>Male</option>
              <option>Female</option>
            </select>

            <select
              onChange={(e)=>setForm({...form,preference:e.target.value})}>
              {preferences.map((p,i)=>(
                <option key={i}>{p}</option>
              ))}
            </select>

            <select
              onChange={(e)=>setForm({...form,state:e.target.value})}>
              <option value="">All States</option>
              {states.map((s,i)=>(
                <option key={i}>{s}</option>
              ))}
            </select>

            <input type="number" placeholder="Adults"
              onChange={(e)=>setForm({...form,adults:e.target.value})}/>

            <input type="number" placeholder="Children"
              onChange={(e)=>setForm({...form,children:e.target.value})}/>

            <select
              onChange={(e)=>setForm({...form,month:e.target.value})}>
              <option value="1">January</option>
              <option value="2">February</option>
              <option value="3">March</option>
              <option value="4">April</option>
              <option value="5">May</option>
              <option value="6">June</option>
              <option value="7">July</option>
              <option value="8">August</option>
              <option value="9">September</option>
              <option value="10">October</option>
              <option value="11">November</option>
              <option value="12">December</option>
            </select>

            <button className="main-btn" onClick={recommend}>
              Show Best Places
            </button>

           
          </div>
        )}

        {/* NLP PAGE */}
        {page==="nlp" && (
          <div className="glass-card">
            <h2>What You Like?</h2>

            <input
              placeholder="peaceful mountains with family"
              onChange={(e)=>setQuery(e.target.value)}
            />

            <select
              onChange={(e)=>setForm({...form,state:e.target.value})}>
              <option value="">Any State</option>
              {states.map((s,i)=>(
                <option key={i}>{s}</option>
              ))}
            </select>

            <button className="main-btn" onClick={recommendNLP}>
              Real NLP Recommend
            </button>

          </div>
        )}

        {/* RESULTS PAGE */}
        {page==="results" && (
          <>
            <div className="glass-card">
              
            </div>

            <div className="cards-grid">
              {results.map((item,index)=>(
                <div className="travel-card" key={index}>
                  <img src={item.image} alt={item.place}/>
                  <div className="card-content">
                    <h3>{item.place}</h3>
                    <p>{item.state}</p>
                    <p>{item.type}</p>
                    <p>{item.best_time}</p>
                    <p>{item.score}% Match</p>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        {/* HISTORY PAGE */}
        {page==="history" && (
          <div className="glass-card">
            <h2>My History</h2>

            {history.map((h,i)=>(
              <div key={i}>
                <p>{h.mode}</p>
                <p>{h.preference || h.query}</p>
                <p>{h.state}</p>
                <p>{new Date(h.date).toLocaleString()}</p>
                <hr/>
              </div>
            ))}

           
          </div>
        )}

        {/* REVIEW PAGE */}
        {page==="review" && (
          <div className="glass-card">
            <h2>Give Review</h2>

            <input placeholder="Place"
              onChange={(e)=>setReview({...review,place:e.target.value})}/>

            <input placeholder="State"
              onChange={(e)=>setReview({...review,state:e.target.value})}/>

            <input type="date"
              onChange={(e)=>setReview({...review,visitDate:e.target.value})}/>

            <input placeholder="Experience"
              onChange={(e)=>setReview({...review,experience:e.target.value})}/>

            <input type="number" min="1" max="5"
              onChange={(e)=>setReview({...review,rating:e.target.value})}/>

            <button className="main-btn" onClick={saveReview}>
              Submit Review
            </button>

            
          </div>
        )}

      </div>
    </div>
  );
}

export default App;