import { Navigate, Route, Routes } from "react-router-dom";
import AppRoutes from "./routes/AppRoutes.jsx";

function App() {
  return (
    <Routes>
      <Route path="/app/*" element={<Navigate to="/" replace />} />
      <Route path="*" element={<AppRoutes />} />
    </Routes>
  );
}

export default App;
