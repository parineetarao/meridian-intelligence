/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'space':  '#050510',
        'teal':   '#00d4aa',
        'amber':  '#f59e0b',
        'danger': '#ef4444',
      },
      fontFamily: {
        'display': ['Space Grotesk', 'sans-serif'],
      },
      keyframes: {
        shimmer: {
          '0%':   { transform: 'translateX(-100%)' },
          '100%': { transform: 'translateX(100%)' },
        },
      },
      animation: {
      shimmer: 'shimmer 2s infinite',
      },
    },
  },
  plugins: [],
}