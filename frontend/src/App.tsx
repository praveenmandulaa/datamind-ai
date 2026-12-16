import { Routes, Route } from "react-router-dom";

import DashboardLayout from "./layouts/DashboardLayout";
import DashboardPage from "./pages/DashboardPage";
import LoginPage from "./pages/LoginPage";
import ForbiddenPage from "./pages/ForbiddenPage";
import AdminPage from "./pages/AdminPage";
import ProtectedRoute from "./components/ProtectedRoute";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/403" element={<ForbiddenPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route index element={<DashboardPage />} />

          {/* Retain existing module routes here. */}

          <Route
            element={
              <ProtectedRoute
                roles={["ADMIN", "SUPERADMIN"]}
              />
            }
          >
            <Route
              path="admin/users"
              element={<AdminPage />}
            />
          </Route>
        </Route>
      </Route>
    </Routes>
  );
}