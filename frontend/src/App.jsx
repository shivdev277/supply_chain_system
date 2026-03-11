import React from "react";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import Home from "./pages/Home";
import Alerts from "./pages/Alerts";
import Reports from "./pages/Reports";

export default function App() {
  return (
    <BrowserRouter>
      <nav style={{ padding: "1rem", background: "#1a1a2e", color: "#eee" }}>
        <strong>&#x26A1; Supply Chain EWS</strong>&nbsp;&nbsp;&nbsp;
        <NavLink to="/" style={{ color: "#ccc", marginRight: 16 }}>Dashboard</NavLink>
        <NavLink to="/alerts" style={{ color: "#ccc", marginRight: 16 }}>Alerts</NavLink>
        <NavLink to="/reports" style={{ color: "#ccc" }}>Reports</NavLink>
      </nav>
      <main style={{ padding: "2rem" }}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
