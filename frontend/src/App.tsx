import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/layout/Layout";
import Dashboard from "./pages/Dashboard";
import RunEvaluation from "./pages/RunEvaluation";
import EvaluationHistory from "./pages/EvaluationHistory";
import EvaluationDetail from "./pages/EvaluationDetail";
import Scenarios from "./pages/Scenarios";
import ReportViewer from "./pages/ReportViewer";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/run" element={<RunEvaluation />} />
          <Route path="/history" element={<EvaluationHistory />} />
          <Route path="/evaluations/:id" element={<EvaluationDetail />} />
          <Route path="/scenarios" element={<Scenarios />} />
          <Route path="/reports/:id" element={<ReportViewer />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
