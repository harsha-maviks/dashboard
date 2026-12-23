import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import useWebSocket from "./useWebSocket";

class MockWebSocket {
  static OPEN = 1;
  static instances = [];

  constructor(url) {
    this.url = url;
    this.readyState = 0;
    this.sent = [];
    MockWebSocket.instances.push(this);
  }

  open() {
    this.readyState = MockWebSocket.OPEN;
    this.onopen?.();
  }

  send(data) {
    this.sent.push(data);
  }

  close() {
    this.readyState = 3;
  }

  message(data) {
    this.onmessage?.({ data });
  }
}

beforeEach(() => {
  MockWebSocket.instances = [];
  vi.stubGlobal("WebSocket", MockWebSocket);
});

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

describe("useWebSocket", () => {
  it("opens the project board URL and reports connecting then connected", () => {
    const { result } = renderHook(() =>
      useWebSocket("project-1", "token-1"),
    );

    expect(result.current.status).toBe("CONNECTING");
    expect(MockWebSocket.instances[0].url).toBe(
      "ws://localhost:8000/ws/projects/project-1/board?token=token-1",
    );

    act(() => MockWebSocket.instances[0].open());
    expect(result.current.status).toBe("CONNECTED");
  });

  it("parses incoming messages and delivers them", () => {
    const onMessage = vi.fn();
    renderHook(() => useWebSocket("project-1", "token-1", onMessage));

    act(() => {
      MockWebSocket.instances[0].open();
      MockWebSocket.instances[0].message('{"event":"PONG"}');
    });

    expect(onMessage).toHaveBeenCalledWith({ event: "PONG" });
  });

  it("reports malformed incoming messages without crashing", () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { result } = renderHook(() =>
      useWebSocket("project-1", "token-1"),
    );

    act(() => MockWebSocket.instances[0].message("{bad"));

    expect(result.current.parseError).toBeInstanceOf(SyntaxError);
  });

  it("sends JSON application event envelopes when open", () => {
    const { result } = renderHook(() =>
      useWebSocket("project-1", "token-1"),
    );
    const socket = MockWebSocket.instances[0];
    act(() => socket.open());

    let sent;
    act(() => {
      sent = result.current.sendMessage("WORK_ITEM_UPDATED", { title: "New" });
    });

    expect(sent).toBe(true);
    expect(JSON.parse(socket.sent[0])).toEqual({
      event: "WORK_ITEM_UPDATED",
      project_id: "project-1",
      payload: { title: "New" },
    });
  });

  it("does not send and reports when the socket is unavailable", () => {
    vi.spyOn(console, "warn").mockImplementation(() => {});
    const { result } = renderHook(() =>
      useWebSocket("project-1", "token-1"),
    );

    let sent;
    act(() => {
      sent = result.current.sendMessage("PING");
    });

    expect(sent).toBe(false);
    expect(console.warn).toHaveBeenCalledWith(
      "WebSocket unavailable; message was not sent.",
    );
  });
});
