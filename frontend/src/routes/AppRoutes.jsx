import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import PublicLayout from "../layouts/PublicLayout.jsx";
import AuthLayout from "../layouts/AuthLayout.jsx";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import PlaceholderPage from "../pages/public/PlaceholderPage.jsx";

function Page({ title, description }) {
  return <PlaceholderPage title={title} description={description} />;
}

const publicItems = [
  { label: "Home", path: "/" },
  { label: "Courses", path: "/courses" },
];

const roleConfig = {
  student: {
    label: "Student",
    items: [
      ["Dashboard", "/student/dashboard"], ["Courses", "/student/courses"],
      ["My Learning", "/student/my-learning"], ["Assignments", "/student/assignments"],
      ["Certificates", "/student/certificates"], ["Profile", "/student/profile"],
    ],
  },
  instructor: {
    label: "Instructor",
    items: [
      ["Dashboard", "/instructor/dashboard"], ["Courses", "/instructor/courses"],
      ["Quizzes", "/instructor/quizzes"], ["Assignments", "/instructor/assignments"],
      ["Submissions", "/instructor/submissions"],
    ],
  },
  admin: {
    label: "Admin",
    items: [
      ["Dashboard", "/admin/dashboard"], ["Users", "/admin/users"],
      ["Instructors", "/admin/instructors"], ["Students", "/admin/students"],
      ["Courses", "/admin/courses"], ["Categories", "/admin/categories"],
      ["Enrollments", "/admin/enrollments"], ["Quizzes", "/admin/quizzes"],
      ["Assignments", "/admin/assignments"], ["Payments", "/admin/payments"],
      ["Certificates", "/admin/certificates"], ["Reports", "/admin/reports"],
      ["Settings", "/admin/settings"],
    ],
  },
};

function DashboardRoutes({ role }) {
  const config = roleConfig[role];
  const location = useLocation();
  const activeItem = config.items.find(([, path]) => location.pathname === path || location.pathname.startsWith(`${path}/`));

  return (
    <DashboardLayout
      role={role}
      title={config.label}
      items={config.items}
      breadcrumbs={[config.label, activeItem?.[0] || "Overview"]}
    >
      <Routes>
        {config.items.map(([label, path]) => (
          <Route key={path} path={path} element={<Page title={label} description={`${config.label} ${label.toLowerCase()} workspace`} />} />
        ))}
        {role === "student" && (
          <>
            <Route path="/student/course/:id" element={<Page title="Course Details" />} />
            <Route path="/student/course/:courseId/lesson/:lessonId" element={<Page title="Lesson" />} />
            <Route path="/student/quizzes/:id" element={<Page title="Quiz" />} />
          </>
        )}
        {role === "instructor" && (
          <>
            <Route path="/instructor/courses/create" element={<Page title="Create Course" />} />
            <Route path="/instructor/courses/:id/edit" element={<Page title="Edit Course" />} />
            <Route path="/instructor/courses/:id/students" element={<Page title="Course Students" />} />
            <Route path="/instructor/courses/:id/analytics" element={<Page title="Course Analytics" />} />
          </>
        )}
        <Route path="*" element={<Navigate to={config.items[0][1]} replace />} />
      </Routes>
    </DashboardLayout>
  );
}

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<PublicLayout items={publicItems} />}>
        <Route path="/" element={<Page title="Learn without limits" description="A modern learning management platform for students and instructors." />} />
        <Route path="/courses" element={<Page title="Explore Courses" />} />
        <Route path="/courses/:id" element={<Page title="Course Details" />} />
      </Route>
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<Page title="Welcome back" />} />
        <Route path="/register" element={<Page title="Create your account" />} />
        <Route path="/forgot-password" element={<Page title="Forgot Password" />} />
        <Route path="/reset-password" element={<Page title="Reset Password" />} />
      </Route>
      <Route path="/student/*" element={<DashboardRoutes role="student" />} />
      <Route path="/instructor/*" element={<DashboardRoutes role="instructor" />} />
      <Route path="/admin/*" element={<DashboardRoutes role="admin" />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
