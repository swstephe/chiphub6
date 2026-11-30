import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { StyledEngineProvider, ThemeProvider, createTheme } from "@mui/material/styles";
import GlobalStyles from "@mui/material/GlobalStyles";
import "./index.css";
import { getConfig } from "./config";
import { connectTaskSocket } from "./store/taskSocket";
import App from "./App.tsx";

connectTaskSocket(`${getConfig().ws_url}/ws/task-updates`);

// A closing dialog hands the page back to screen readers at once, not after its
// fade-out, and is not hidden itself: Chrome warns when the focused element is
// inside something aria-hidden.
const theme = createTheme({
    components: {
        MuiDialog: { defaultProps: { closeAfterTransition: false, "aria-hidden": false } },
    },
});

createRoot(document.getElementById("root")!).render(
    <StrictMode>
        <StyledEngineProvider enableCssLayer>
            <GlobalStyles styles="@layer theme, base, mui, components, utilities;" />
            <ThemeProvider theme={theme}>
                <App />
            </ThemeProvider>
        </StyledEngineProvider>
    </StrictMode>,
);
