import { useEffect, useState } from "react";
import type { WritableAtom } from "nanostores";
import SearchIcon from "@mui/icons-material/Search";
import { InputAdornment, TextField } from "@mui/material";

/**
 * Search field for a list. The list store refetches from the backend when
 * `$query` changes, so the atom is only updated once typing has paused.
 */
export function SearchBox({
    $query,
    label,
    delay = 300,
}: {
    $query: WritableAtom<string>;
    label: string;
    delay?: number;
}) {
    const [text, setText] = useState(() => $query.get());

    useEffect(() => {
        const timer = setTimeout(() => $query.set(text.trim()), delay);
        return () => clearTimeout(timer);
    }, [$query, text, delay]);

    return (
        <TextField
            type="search"
            size="small"
            fullWidth
            placeholder={label}
            value={text}
            onChange={(e) => setText(e.target.value)}
            slotProps={{
                htmlInput: { "aria-label": label },
                input: {
                    startAdornment: (
                        <InputAdornment position="start">
                            <SearchIcon fontSize="small" />
                        </InputAdornment>
                    ),
                },
            }}
        />
    );
}
