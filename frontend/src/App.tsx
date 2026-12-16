import { lazy, Suspense } from "react";
const IntelligencePage = lazy(() => import("./pages/IntelligencePage"));
import { Routes, Route } from "react-router-dom";

import DashboardLayout from "./layouts/DashboardLayout";
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const LoginPage = lazy(() => import("./pages/LoginPage"));
const ForbiddenPage = lazy(() => import("./pages/ForbiddenPage"));
const AdminPage = lazy(() => import("./pages/AdminPage"));
const DatasetsPage = lazy(() => import("./pages/DatasetsPage"));

import ProtectedRoute from "./components/ProtectedRoute";

export default function App() {
  return (
    <Suspense fallback={<div role="status" className="p-8">Loading workspace…</div>}><Routes>

      <Route path="/login" element={<LoginPage />} />

      <Route path="/403" element={<ForbiddenPage />} />

      <Route element={<ProtectedRoute />}>

        <Route element={<DashboardLayout />}>

          <Route index element={<DashboardPage />} />

          <Route path="datasets" element={<DatasetsPage />} />
<Route path="batch" element={<IntelligencePage key="batch" mode="Batch Upload" />} />
<Route path="cleaning" element={<IntelligencePage key="cleaning" mode="Cleaning" />} />
<Route path="analytics" element={<IntelligencePage key="analytics" mode="Data Analytics" />} />
<Route path="training" element={<IntelligencePage key="training" mode="Model Training" />} />
<Route path="forecasting" element={<IntelligencePage key="forecasting" mode="Forecasting" />} />
<Route path="assistant" element={<IntelligencePage key="assistant" mode="AI Assistant" />} />
<Route path="registry" element={<IntelligencePage key="registry" mode="Model Registry" />} />

          <Route
            element={
              <ProtectedRoute roles={["ADMIN", "SUPERADMIN"]} />
            }
          >
            <Route path="admin/users" element={<AdminPage />} />
          </Route>

        </Route>

      </Route>

    </Routes></Suspense>
  );
}