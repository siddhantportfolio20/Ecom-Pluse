
import {
  LayoutDashboard,
  TrendingUp,
  Package,
  MapPin,
  Truck,
  Users
} from "lucide-react";

function Sidebar({ activePage, setActivePage }) {

  const navigation = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Sales Analytics", icon: TrendingUp },
    { name: "Product Analytics", icon: Package },
    { name: "Geographical Analytics", icon: MapPin },
    { name: "Delivery Analytics", icon: Truck },
    { name: "Customer Reviews", icon: Users }
  ];

  return (
    <aside className="sidebar">

      <div className="brand">
        <div className="brand-icon">E</div>
        <h2>EcomPulse</h2>
      </div>

      <p className="menu-heading">MAIN MENU</p>

      <nav>
        {navigation.map((item) => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              className={
                activePage === item.name
                  ? "nav-item active"
                  : "nav-item"
              }
              onClick={() => setActivePage(item.name)}
            >
              <Icon size={19} />
              <span>{item.name}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <p>ECOMMERCE ANALYTICS</p>
        <span>Powered by Python & React</span>
      </div>

    </aside>
  );
}

export default Sidebar;
