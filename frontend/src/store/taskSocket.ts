import { normalizeTaskPayload, updateTask } from "./tasks";

let socket: WebSocket | null = null;

export function connectTaskSocket(url: string) {
    if (
        socket &&
        (socket.readyState === WebSocket.OPEN ||
            socket.readyState === WebSocket.CONNECTING)
    ) {
        return;
    }

    const ws = new WebSocket(url);
    socket = ws;

    ws.addEventListener("message", (event) => {
        try {
            const task = normalizeTaskPayload(JSON.parse(event.data));
            if (task) updateTask(task);
        } catch (error) {
            console.error("Invalid task event", error);
        }
    });

    ws.addEventListener("close", () => {
        if (socket === ws) socket = null;
    });

    ws.addEventListener("error", (error) => {
        console.error("Task socket error", error);
    });
}

export function disconnectTaskSocket() {
    const ws = socket;
    socket = null;
    ws?.close();
}
