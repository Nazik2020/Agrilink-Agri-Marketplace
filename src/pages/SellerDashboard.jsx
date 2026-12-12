import { Outlet } from "react-router-dom";
import Sidebar from "../components/SellerDashboard/MainSidebar/Sidebar"; // ✅ adjust path as needed

export default function SellerDashboard() {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col lg:flex-row">
      {/* Use your custom sidebar */}
      <Sidebar />

      {/* Page content */}
      <main className="min-w-0 flex-1 p-4 sm:p-6">
        <Outlet />
      </main>
    </div>
  );
}
