import { Autocomplete, TextField } from "@mui/material";

import type { ContactSchema } from "../store/schemas/contact";

/** Multi-select of contacts, shown as chips. */
export function ContactPicker({
    label,
    contacts,
    value,
    onChange,
    disabled,
}: {
    label: string;
    contacts: ContactSchema[];
    value: ContactSchema[];
    onChange: (value: ContactSchema[]) => void;
    disabled?: boolean;
}) {
    return (
        <Autocomplete
            multiple
            size="small"
            disabled={disabled}
            options={contacts}
            value={value}
            onChange={(_, selected) => onChange(selected)}
            getOptionLabel={(contact) => `${contact.name} <${contact.email}>`}
            isOptionEqualToValue={(option, selected) => option.id === selected.id}
            noOptionsText="No contacts"
            renderInput={(params) => <TextField {...params} label={label} />}
        />
    );
}
