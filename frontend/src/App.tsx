import { useState, type ReactNode, type SyntheticEvent } from "react";
import { AppBar, Box, CssBaseline, Tab, Tabs, Toolbar, Typography } from "@mui/material";
import ContactsOutlinedIcon from "@mui/icons-material/ContactsOutlined";
import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
import EventOutlinedIcon from "@mui/icons-material/EventOutlined";
import MailOutlinedIcon from "@mui/icons-material/MailOutlined";
import CheckBoxOutlinedIcon from "@mui/icons-material/CheckBoxOutlined";

import { TaskStatusSnackbar } from "./components/TaskStatusSnackbar";
import { ContactsTab } from "./components/tabs/ContactsTab";
import { DocsTab } from "./components/tabs/DocsTab";
import { EventsTab } from "./components/tabs/EventsTab";
import { MessagesTab } from "./components/tabs/MessagesTab";
import { TodosTab } from "./components/tabs/TodosTab";

const tabs = [
    {
        key: "contacts",
        label: "Contacts",
        icon: <ContactsOutlinedIcon fontSize="small" />,
        wide: false,
    },
    { key: "docs", label: "Docs", icon: <DescriptionOutlinedIcon fontSize="small" />, wide: true },
    { key: "events", label: "Events", icon: <EventOutlinedIcon fontSize="small" />, wide: true },
    { key: "messages", label: "Messages", icon: <MailOutlinedIcon fontSize="small" />, wide: true },
    { key: "todos", label: "Todos", icon: <CheckBoxOutlinedIcon fontSize="small" />, wide: false },
] as const;

type TabKey = (typeof tabs)[number]["key"];

const panels: Record<TabKey, ReactNode> = {
    contacts: <ContactsTab />,
    docs: <DocsTab />,
    events: <EventsTab />,
    messages: <MessagesTab />,
    todos: <TodosTab />,
};

function App() {
    const [tab, setTab] = useState<TabKey>("contacts");

    const handleChange = (_: SyntheticEvent, value: TabKey) => {
        setTab(value);
    };

    const wide = tabs.find((t) => t.key === tab)?.wide;

    return (
        <>
            <CssBaseline />
            <Box className="flex h-dvh flex-col bg-slate-50 text-slate-900">
                <AppBar
                    position="static"
                    elevation={0}
                    color="inherit"
                    className="border-b border-slate-200"
                >
                    <Toolbar variant="dense" className="min-h-12!">
                        <Typography variant="h6" className="font-semibold tracking-tight">
                            Office
                        </Typography>
                    </Toolbar>
                    <Tabs
                        value={tab}
                        onChange={handleChange}
                        variant="scrollable"
                        scrollButtons="auto"
                        aria-label="Office sections"
                        className="min-h-12!"
                    >
                        {tabs.map((t) => (
                            <Tab
                                key={t.key}
                                value={t.key}
                                label={t.label}
                                icon={t.icon}
                                iconPosition="start"
                                className="min-h-12! text-transform-none"
                            />
                        ))}
                    </Tabs>
                </AppBar>

                <Box
                    component="main"
                    className={`mx-auto flex min-h-0 w-full flex-1 flex-col bg-white shadow-sm ${wide ? "max-w-6xl" : "max-w-lg"}`}
                >
                    {panels[tab]}
                </Box>

                <TaskStatusSnackbar />
            </Box>
        </>
    );
}

export default App;
