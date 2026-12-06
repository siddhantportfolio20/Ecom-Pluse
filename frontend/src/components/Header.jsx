
import { CalendarDays, Bell, UserCircle } from "lucide-react";

function Header({ activePage }) {
  const currentDate = new Date().toLocaleDateString("en-IN", {
    day: "numeric",
    month: "long",
    year: "numeric"
  });

  return (
    <header className="header">

      <div className="header-title">
        <h1>{activePage}</h1>
        <p>Welcome to your EcomPulse analytics dashboard</p>
      </div>

      <div className="header-right">

        <div className="header-date">
          <CalendarDays size={17} />
          <span>{currentDate}</span>
        </div>

        <button className="notification-btn">
          <Bell size={19} />
        </button>

        <div className="profile">
          <UserCircle size={30} />
        </div>

      </div>

    </header>
  );
}

export default Header;
