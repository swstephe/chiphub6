import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { $tasks } from "./tasks";
import { connectTaskSocket, disconnectTaskSocket } from "./taskSocket";

class FakeWebSocket extends EventTarget {
    static CONNECTING = 0;
    static OPEN = 1;
    static CLOSING = 2;
    static CLOSED = 3;
    static instances: FakeWebSocket[] = [];

    readyState = FakeWebSocket.CONNECTING;
    url: string;

    constructor(url: string) {
        super();
        this.url = url;
        FakeWebSocket.instances.push(this);
    }

    close = vi.fn(() => {
        this.readyState = FakeWebSocket.CLOSED;
        this.dispatchEvent(new Event("close"));
    });

    receive(data: string) {
        this.dispatchEvent(new MessageEvent("message", { data }));
    }
}

beforeEach(() => {
    FakeWebSocket.instances = [];
    vi.stubGlobal("WebSocket", FakeWebSocket);
    $tasks.set({});
});

afterEach(() => {
    disconnectTaskSocket();
});

describe("connectTaskSocket", () => {
    it("opens a socket to the url", () => {
        connectTaskSocket("ws://test/ws");
        expect(FakeWebSocket.instances.map((ws) => ws.url)).toEqual(["ws://test/ws"]);
    });

    it("does not open a second socket while one is connecting or open", () => {
        connectTaskSocket("ws://test/ws");
        connectTaskSocket("ws://test/ws");
        FakeWebSocket.instances[0].readyState = FakeWebSocket.OPEN;
        connectTaskSocket("ws://test/ws");
        expect(FakeWebSocket.instances).toHaveLength(1);
    });

    it("opens a new socket once the old one has closed", () => {
        connectTaskSocket("ws://test/ws");
        FakeWebSocket.instances[0].close();
        connectTaskSocket("ws://test/ws");
        expect(FakeWebSocket.instances).toHaveLength(2);
    });

    it("stores task events it receives", () => {
        connectTaskSocket("ws://test/ws");
        FakeWebSocket.instances[0].receive(
            JSON.stringify({ task_id: "a", status: "running", updated_at: "t1" }),
        );
        expect($tasks.get().a).toMatchObject({ taskId: "a", status: "running" });
    });

    it("ignores payloads that are not task events", () => {
        connectTaskSocket("ws://test/ws");
        FakeWebSocket.instances[0].receive(JSON.stringify({ hello: "world" }));
        expect($tasks.get()).toEqual({});
    });

    it("logs and survives invalid JSON", () => {
        const error = vi.spyOn(console, "error").mockImplementation(() => {});
        connectTaskSocket("ws://test/ws");
        const ws = FakeWebSocket.instances[0];
        ws.receive("{not json");
        expect(error).toHaveBeenCalledWith("Invalid task event", expect.any(SyntaxError));

        ws.receive(JSON.stringify({ taskId: "b", status: "queued" }));
        expect($tasks.get().b).toBeDefined();
    });
});

describe("disconnectTaskSocket", () => {
    it("closes the socket so the next connect opens a new one", () => {
        connectTaskSocket("ws://test/ws");
        const ws = FakeWebSocket.instances[0];
        ws.readyState = FakeWebSocket.OPEN;
        disconnectTaskSocket();
        expect(ws.close).toHaveBeenCalled();
        connectTaskSocket("ws://test/ws");
        expect(FakeWebSocket.instances).toHaveLength(2);
    });

    it("does nothing without a socket", () => {
        expect(() => disconnectTaskSocket()).not.toThrow();
    });
});
