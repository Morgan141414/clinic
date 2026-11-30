/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: [
    "./index.html",
    "./frontend/src/**/*.{ts,tsx}",
  ],
  theme: {
    container: {
      center: true,
      padding: "2rem",
      screens: {
        "2xl": "1400px",
      },
    },
    extend: {
      colors: {
        // Dental Atelier Design System
        ivory: "#F7F8FA",
        navy: "#18364B",
        "navy-light": "#1B3545",
        "soft-blue": "#DCE9EC",
        "warm-sand": "#E9E3D8",
        muted: {
          DEFAULT: "#75838A",
          foreground: "#F7F8FA",
        },
        // shadcn/ui compatible tokens
        border: "#DFE6E8",
        input: "#DFE6E8",
        ring: "#18364B",
        background: "#F7F8FA",
        foreground: "#18364B",
        primary: {
          DEFAULT: "#18364B",
          foreground: "#F7F8FA",
        },
        secondary: {
          DEFAULT: "#DCE9EC",
          foreground: "#18364B",
        },
        destructive: {
          DEFAULT: "#DC2626",
          foreground: "#FAFAFA",
        },
        accent: {
          DEFAULT: "#E9E3D8",
          foreground: "#18364B",
        },
        popover: {
          DEFAULT: "#FFFFFF",
          foreground: "#18364B",
        },
        card: {
          DEFAULT: "#FFFFFF",
          foreground: "#18364B",
        },
        sidebar: {
          DEFAULT: "#FFFFFF",
          foreground: "#18364B",
          primary: "#18364B",
          "primary-foreground": "#F7F8FA",
          accent: "#E6F0F1",
          "accent-foreground": "#18364B",
          border: "#E2E9E9",
          ring: "#18364B",
        },
        // Status colors
        success: "#16A34A",
        warning: "#F59E0B",
        info: "#3B82F6",
      },
      fontFamily: {
        sans: ["Manrope", "system-ui", "sans-serif"],
        display: ["Cormorant Garamond", "Georgia", "serif"],
      },
      borderRadius: {
        lg: "12px",
        md: "8px",
        sm: "4px",
        xl: "16px",
        "2xl": "20px",
      },
      boxShadow: {
        "soft": "0 2px 8px rgba(24, 54, 75, 0.06)",
        "card": "0 4px 16px rgba(24, 54, 75, 0.08)",
        "elevated": "0 8px 32px rgba(24, 54, 75, 0.12)",
        "modal": "0 25px 80px rgba(24, 54, 75, 0.25)",
      },
      keyframes: {
        "accordion-down": {
          from: { height: "0" },
          to: { height: "var(--radix-accordion-content-height)" },
        },
        "accordion-up": {
          from: { height: "var(--radix-accordion-content-height)" },
          to: { height: "0" },
        },
        "fade-in": {
          from: { opacity: "0", transform: "translateY(8px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "accordion-down": "accordion-down 0.2s ease-out",
        "accordion-up": "accordion-up 0.2s ease-out",
        "fade-in": "fade-in 0.3s ease-out",
      },
    },
  },
  plugins: [
    require("@tailwindcss/typography"),
    require("@tailwindcss/forms"),
  ],
}
