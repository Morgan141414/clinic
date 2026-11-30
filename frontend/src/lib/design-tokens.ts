// Dental Atelier — Design Tokens
// Based on European Medical Luxury design concept

export const colors = {
  ivory: "#F7F8FA",
  navy: "#18364B",
  navyLight: "#1B3545",
  softBlue: "#DCE9EC",
  warmSand: "#E9E3D8",
  muted: "#75838A",
  line: "#DFE6E8",
  cream: "#F7F8FA",
} as const

export const typography = {
  fontSans: "Manrope, system-ui, sans-serif",
  fontDisplay: "'Cormorant Garamond', Georgia, serif",
} as const

export const spacing = {
  headerHeight: "80px",
  sidebarWidth: "260px",
  containerMaxWidth: "1200px",
  borderRadius: {
    sm: "4px",
    md: "8px",
    lg: "12px",
    xl: "16px",
    "2xl": "20px",
  },
} as const

// Appointment status colors for calendar
export const appointmentColors: Record<string, string> = {
  new: "#3B82F6",
  confirmed: "#16A34A",
  completed: "#6B7280",
  cancelled: "#DC2626",
  no_show: "#F59E0B",
}

// Tooth condition colors for odontogram
export const toothConditionColors: Record<string, string> = {
  healthy: "#16A34A",
  caries: "#DC2626",
  pulpitis: "#F59E0B",
  periodontitis: "#EA580C",
  filling: "#3B82F6",
  crown: "#7C3AED",
  implant: "#0EA5E9",
  missing: "#9CA3AF",
  needs_treatment: "#F59E0B",
}
