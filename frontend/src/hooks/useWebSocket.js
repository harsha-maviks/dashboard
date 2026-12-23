import { useCallback, useEffect, useRef, useState } from "react";

const DEFAULT_WS_BASE_URL = "ws://localhost:8000";
const DEFAULT_MAX_RECONNECT_ATTEMPTS = 5;
const DEFAULT_HEARTBEAT_INTERVAL_MS = 30_000;

export default function useWebSocket(
  projectId,
  token,
  onMessageReceived,
  options = {},
) {
  const socketRef = useRef(null);
  const callbackRef = useRef(onMessageReceived);
  const reconnectTimerRef = useRef(null);
  const heartbeatTimerRef = useRef(null);
  const reconnectAttemptsRef = useRef(0);
  const intentionalCloseRef = useRef(false);
  const [status, setStatus] = useState("DISCONNECTED");
  const [parseError, setParseError] = useState(null);
  const maxReconnectAttempts =
    options.maxReconnectAttempts ?? DEFAULT_MAX_RECONNECT_ATTEMPTS;
  const heartbeatIntervalMs =
    options.heartbeatIntervalMs ?? DEFAULT_HEARTBEAT_INTERVAL_MS;

  useEffect(() => {
    callbackRef.current = onMessageReceived;
  }, [onMessageReceived]);

  useEffect(() => {
    if (!projectId || !token) {
      setStatus("DISCONNECTED");
      return undefined;
    }

    let disposed = false;
    let activeSocket = null;
    intentionalCloseRef.current = false;
    const baseUrl =
      (typeof import.meta !== "undefined" &&
        import.meta.env &&
        import.meta.env.VITE_WS_BASE_URL) ||
      DEFAULT_WS_BASE_URL;
    const url = `${baseUrl}/ws/projects/${encodeURIComponent(projectId)}/board?token=${encodeURIComponent(token)}`;

    const clearHeartbeat = () => {
      if (heartbeatTimerRef.current !== null) {
        clearInterval(heartbeatTimerRef.current);
        heartbeatTimerRef.current = null;
      }
    };

    const connect = () => {
      if (disposed) return;

      setStatus(reconnectAttemptsRef.current > 0 ? "RECONNECTING" : "CONNECTING");
      setParseError(null);
      const socket = new WebSocket(url);
      activeSocket = socket;
      socketRef.current = socket;

      socket.onopen = () => {
        if (disposed) return;
        reconnectAttemptsRef.current = 0;
        setStatus("CONNECTED");
        clearHeartbeat();
        heartbeatTimerRef.current = setInterval(() => {
          if (socket.readyState === WebSocket.OPEN) {
            socket.send(
              JSON.stringify({
                event: "PING",
                project_id: projectId,
                payload: {},
              }),
            );
          }
        }, heartbeatIntervalMs);
      };

      socket.onclose = (closeEvent) => {
        clearHeartbeat();
        if (socketRef.current === socket) socketRef.current = null;
        if (disposed || intentionalCloseRef.current || closeEvent.code === 1000) {
          if (!disposed) setStatus("DISCONNECTED");
          return;
        }

        if (reconnectAttemptsRef.current >= maxReconnectAttempts) {
          setStatus("CLOSED");
          return;
        }

        setStatus("RECONNECTING");
        const delay = Math.min(
          1000 * 2 ** reconnectAttemptsRef.current,
          30000,
        );
        reconnectAttemptsRef.current += 1;
        reconnectTimerRef.current = setTimeout(connect, delay);
      };

      socket.onerror = () => {
        if (!disposed) setStatus("RECONNECTING");
      };

      socket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          setParseError(null);
          callbackRef.current?.(message);
        } catch (error) {
          setParseError(error);
          console.error("Failed to parse WebSocket message", error);
        }
      };
    };

    connect();

    return () => {
      disposed = true;
      intentionalCloseRef.current = true;
      if (reconnectTimerRef.current !== null) {
        clearTimeout(reconnectTimerRef.current);
        reconnectTimerRef.current = null;
      }
      clearHeartbeat();
      const socket = activeSocket;
      activeSocket = null;
      socketRef.current = null;
      if (socket && socket.readyState !== 3) socket.close(1000, "Component cleanup");
    };
  }, [projectId, token, heartbeatIntervalMs, maxReconnectAttempts]);

  const sendMessage = useCallback(
    (event, payload = {}) => {
      const socket = socketRef.current;
      if (!socket || socket.readyState !== WebSocket.OPEN) {
        console.warn("WebSocket unavailable; message was not sent.");
        return false;
      }

      socket.send(
        JSON.stringify({
          event,
          project_id: projectId,
          payload,
        }),
      );
      return true;
    },
    [projectId],
  );

  return { status, sendMessage, parseError };
}
