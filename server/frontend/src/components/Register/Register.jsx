import React, { useState } from "react";
import "./Register.css";
import user_icon from "../assets/person.png";
import email_icon from "../assets/email.png";
import password_icon from "../assets/password.png";
import Header from "../Header/Header";

const Register = () => {
  const [userName, setUserName] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const register = async (e) => {
    // Stop the browser from reloading the page when the form is submitted
    e.preventDefault();

    const res = await fetch("/djangoapp/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ userName, firstName, lastName, email, password }),
    });

    const json = await res.json();
    if (json.status === "Authenticated") {
      sessionStorage.setItem("username", json.userName);
      window.location.href = "/";
    } else if (json.error === "Already Registered") {
      alert("This username is already registered.");
    } else {
      alert("The account could not be created.");
    }
  };

  return (
    <div>
      <Header />
      <div className="register_container">
        <div className="header">Sign Up</div>
        <form onSubmit={register}>
          <div className="inputs">
            <div className="input">
              <img src={user_icon} className="img_icon" alt="" />
              <input type="text" name="username" placeholder="Username" aria-label="Username" className="input_field" required onChange={(e) => setUserName(e.target.value)} />
            </div>
            <div className="input">
              <img src={user_icon} className="img_icon" alt="" />
              <input type="text" name="first_name" placeholder="First Name" aria-label="First Name" className="input_field" required onChange={(e) => setFirstName(e.target.value)} />
            </div>
            <div className="input">
              <img src={user_icon} className="img_icon" alt="" />
              <input type="text" name="last_name" placeholder="Last Name" aria-label="Last Name" className="input_field" required onChange={(e) => setLastName(e.target.value)} />
            </div>
            <div className="input">
              <img src={email_icon} className="img_icon" alt="" />
              <input type="email" name="email" placeholder="Email" aria-label="Email" className="input_field" required onChange={(e) => setEmail(e.target.value)} />
            </div>
            <div className="input">
              <img src={password_icon} className="img_icon" alt="" />
              <input type="password" name="password" placeholder="Password" aria-label="Password" className="input_field" required onChange={(e) => setPassword(e.target.value)} />
            </div>
          </div>
          <div className="submit_panel">
            <input className="submit" type="submit" value="Register" />
          </div>
        </form>
      </div>
    </div>
  );
};

export default Register;
