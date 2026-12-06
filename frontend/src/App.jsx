
import { useState } from "react";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";

import Overview from "./pages/Overview";
import SalesAnalytics from "./pages/SalesAnalytics";
import ProductAnalytics from "./pages/ProductAnalytics";
import GeographicalAnalytics from "./pages/GeographicalAnalytics";
import DeliveryAnalytics from "./pages/DeliveryAnalytics";
import CustomerReviews from "./pages/CustomerReviews";
import "./App.css";
function App() {
  const [activePage, setActivePage] = useState("Overview");

  const renderPage = () => {
    switch (activePage) {
      case "Sales Analytics":
        return <SalesAnalytics />;

      case "Product Analytics":
        return <ProductAnalytics />;

      case "Geographical Analytics":
        return <GeographicalAnalytics />;

      case "Delivery Analytics":
        return <DeliveryAnalytics />;

      case "Customer Reviews":
        return <CustomerReviews />;

      default:
        return <Overview />;
    }
  };

  return (
    <div className="dashboard">

      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-content">

        <Header activePage={activePage} />

        {renderPage()}

      </main>

    </div>
  );
}

export default App;

