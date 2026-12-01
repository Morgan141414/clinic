import { createBrowserRouter, RouterProvider } from "react-router-dom"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { PublicLayout } from "@/layouts/PublicLayout"
import { AdminLayout } from "@/layouts/AdminLayout"
import { HomePage } from "@/pages/public/HomePage"
import { LoginPage } from "@/pages/admin/LoginPage"
import { DashboardPage } from "@/pages/admin/DashboardPage"
import { SmartBookingPage } from "@/pages/public/SmartBookingPage"
import { RequestsPage } from "@/pages/admin/RequestsPage"
import { ClinicalWorkspacePage } from "@/pages/admin/ClinicalWorkspacePage"

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

const router = createBrowserRouter([
  {
    path: "/",
    element: <PublicLayout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "booking", element: <SmartBookingPage /> },
      // Future public routes:
      // { path: "services", element: <ServicesPage /> },
      // { path: "services/:slug", element: <ServiceDetailPage /> },
      // { path: "doctors", element: <DoctorsPage /> },
      // { path: "doctors/:id", element: <DoctorProfilePage /> },
      // { path: "prices", element: <PricesPage /> },
      // { path: "promotions", element: <PromotionsPage /> },
      // { path: "reviews", element: <ReviewsPage /> },
      // { path: "contacts", element: <ContactsPage /> },
    ],
  },
  {
    path: "/admin/login",
    element: <LoginPage />,
  },
  {
    path: "/admin",
    element: <AdminLayout />,
    children: [
      { index: true, element: <DashboardPage /> },
      { path: "requests", element: <RequestsPage /> },
      { path: "clinical-workspace/:patientId", element: <ClinicalWorkspacePage /> },
      { path: "clinical-workspace", element: <ClinicalWorkspacePage /> },
      // Future admin routes:
      // { path: "patients", element: <PatientsPage /> },
      // { path: "patients/:id", element: <PatientDetailPage /> },
      // { path: "schedule", element: <SchedulePage /> },
      // { path: "doctors", element: <DoctorsManagementPage /> },
      // { path: "treatment-plans", element: <TreatmentPlansPage /> },
      // { path: "finances", element: <FinancesPage /> },
      // { path: "analytics", element: <AnalyticsPage /> },
      // { path: "media", element: <MediaPage /> },
      // { path: "promotions", element: <PromotionsManagementPage /> },
      // { path: "services", element: <ServicesManagementPage /> },
      // { path: "reviews", element: <ReviewsManagementPage /> },
      // { path: "settings", element: <SettingsPage /> },
      // { path: "users", element: <UsersPage /> },
      // { path: "audit-log", element: <AuditLogPage /> },
    ],
  },
])

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  )
}
