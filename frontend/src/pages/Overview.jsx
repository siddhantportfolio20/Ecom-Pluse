
import { useEffect, useState } from "react";
import {
  BarChart,
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";
import {
  IndianRupee,
  ShoppingCart,
  Package,
  TrendingUp,
  Star,
  ThumbsUp
} from "lucide-react";
function formatMonth(month) {
  const date = new Date(`${month}-01T00:00:00`);
  return date.toLocaleDateString("en-IN", {
    month: "short",
    year: "2-digit"
  });
}
function Overview() {
  const [analytics, setAnalytics] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/data/dashboard.json")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to load dashboard data");
        }
        return response.json();
      })
      .then((data) => setAnalytics(data))
      .catch((err) => setError(err.message));
  }, []);

  if (error) {
    return <div className="content-area">{error}</div>;
  }

  if (!analytics) {
    return (
      <div className="loading-screen">
        Loading EcomPulse analytics...
      </div>
    );
  }

  const overview = analytics.overview;

  const kpiData = [
    {
      title: "Total Revenue",
      value: `₹${(overview.total_revenue / 10000000).toFixed(2)} Cr`,
      description: "Total sales revenue",
      icon: IndianRupee
    },
    {
      title: "Total Orders",
      value: overview.total_orders.toLocaleString("en-IN"),
      description: "Unique orders",
      icon: ShoppingCart
    },
    {
      title: "Products Sold",
      value: overview.total_items.toLocaleString("en-IN"),
      description: "Total items sold",
      icon: Package
    },
    {
      title: "Average Order Value",
      value: `₹${overview.average_order_value.toFixed(2)}`,
      description: "Revenue per order",
      icon: TrendingUp
    },
    {
      title: "Average Rating",
      value: `${overview.average_rating} / 5`,
      description: "Customer satisfaction",
      icon: Star
    },
    {
      title: "Positive Reviews",
      value: `${overview.positive_reviews}%`,
      description: "4 and 5 star reviews",
      icon: ThumbsUp
    }
  ];

  return (
    <div className="content-area">

      <div className="welcome-card">
        <div>
          <p className="welcome-label">ECOMPULSE ANALYTICS</p>
          <h2>Business Performance Overview</h2>
          <p>
            Monitor your e-commerce sales, products,
            customers and delivery performance.
          </p>
        </div>

        <div className="welcome-icon">
          <TrendingUp size={48} />
        </div>
      </div>

      <div className="section-heading">
        <h2>Business Overview</h2>
        <span>Live from generated dashboard data</span>
      </div>

      <div className="kpi-grid">

        {kpiData.map((item) => {
          const Icon = item.icon;

          return (
            <div className="kpi-card" key={item.title}>
              <div className="kpi-top">
                <span>{item.title}</span>

                <div className="kpi-icon">
                  <Icon size={21} />
                </div>
              </div>

              <h3>{item.value}</h3>
              <p>{item.description}</p>
            </div>
          );
        })}

      </div>
        <div className="charts-grid">
  <div className="chart-card">
    <div className="chart-heading">
      <div>
        <h3>Monthly Sales Performance</h3>
        <p>Revenue and order trends over time</p>
      </div>
    </div>
        <div className="chart-card">
  <div className="chart-heading">
    <h3>Top 5 Product Categories</h3>
    <p>Categories ranked by total revenue</p>
  </div>

  <ResponsiveContainer width="100%" height={320}>
    <BarChart
      data={analytics.categories.slice(0, 5)}
      layout="vertical"
      margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
    >
      <CartesianGrid strokeDasharray="3 3" horizontal={false} />

      <XAxis
        type="number"
        tickFormatter={(value) => `₹${(value / 100000).toFixed(1)}L`}
        tick={{ fontSize: 11 }}
      />

      <YAxis
        type="category"
        dataKey="product_category_name_english"
        width={145}
        tickFormatter={(value) =>
          value.replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase())
        }
        tick={{ fontSize: 11 }}
      />

      <Tooltip
        formatter={(value) => [
          `₹${Number(value).toLocaleString("en-IN", {
            maximumFractionDigits: 2
          })}`,
          "Revenue"
        ]}
      />

      <Bar
        dataKey="revenue"
        name="Revenue"
        fill="#4f46e5"
        radius={[0, 5, 5, 0]}
        barSize={25}
      />
    </BarChart>
  </ResponsiveContainer>
</div>
    <ResponsiveContainer width="100%" height={320}>
      <ComposedChart
        data={analytics.monthly_sales}
        margin={{ top: 15, right: 20, left: 10, bottom: 5 }}
      >
        <CartesianGrid strokeDasharray="3 3" vertical={false} />

        <XAxis
          dataKey="month"
          tickFormatter={formatMonth}
          tick={{ fontSize: 12 }}
        />

        <YAxis
          yAxisId="revenue"
          tickFormatter={(value) => `₹${(value / 100000).toFixed(1)}L`}
          tick={{ fontSize: 12 }}
        />

        <YAxis
          yAxisId="orders"
          orientation="right"
          tick={{ fontSize: 12 }}
        />

        <Tooltip
          labelFormatter={formatMonth}
          formatter={(value, name) => [
            name === "Revenue"
              ? `₹${Number(value).toLocaleString("en-IN")}`
              : Number(value).toLocaleString("en-IN"),
            name
          ]}
        />

        <Legend />

        <Bar
          yAxisId="revenue"
          dataKey="revenue"
          name="Revenue"
          fill="#4f46e5"
          radius={[5, 5, 0, 0]}
          barSize={22}
        />

        <Line
          yAxisId="orders"
          dataKey="orders"
          name="Orders"
          stroke="#f59e0b"
          strokeWidth={2}
          dot={false}
        />
      </ComposedChart>
    </ResponsiveContainer>
  </div>
</div>
    </div>
    
  );
}

export default Overview;
