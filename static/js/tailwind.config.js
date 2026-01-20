// Tailwind CSS Configuration
tailwind.config = {
    darkMode: "class",
    theme: {
        extend: {
            colors: {
                "primary": "#84CC16",
                "secondary": "#FFD5AA",
                "text-main": "#1F2937",
                "background-light": "#D1D5DB",
                "background-dark": "#0F172A"
            },
            fontFamily: {
                "display": ["Inter", "sans-serif"]
            },
            borderRadius: {
                "DEFAULT": "0.5rem",
                "lg": "0.75rem",
                "xl": "1rem",
                "full": "9999px"
            }
        }
    }
};