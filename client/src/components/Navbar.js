"use client";

export default function Navbar() {
  const logout = () => {
    localStorage.removeItem("token");
    window.location.href = "/login";
  };

  return (
    <nav className="nav">
      <div className="container">
        <div className="navInner">
          <div className="brand">CodeBase Brain</div>

          <button onClick={logout} className="btnText">
            Log out
          </button>
        </div>
      </div>
    </nav>
  );
}