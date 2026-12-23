import { useCallback, useEffect, useRef, useState } from "react";

const DEFAULT_WS_BASE_URL = "ws://localhost:8000";

export default function useWebSocket(projectId, token, onMessageReceived) {
  const socketRef = useRef(null);
  const callbackRef = useRef(onMessageReceived);
  const [status, setStatus] = useState("DISCONNECTED");
  const [parseError, setParseError] = useState(null);

  useEffect(() => {
    callbackRef.current = onMessageReceived;
  }, [onMessageReceived]);

  useEffect(() => {
    if (!projectId || !token) {
      setStatus("DISCONNECTED");
      return undefined;
    }

    const baseUrl =
      (typeof import.meta !== "undefined" &&
        import.meta.env &&
        import.meta.env.VITE_WS_BASE_URL) ||
      DEFAULT_WS_BASE_URL;
    const url = `${baseUrl}/ws/projects/${encodeURIComponent(projectId)}/board?token=${encodeURIComponent(token)}`;

    setStatus("CONNECTING");
    setParseError(null);
    const socket = new WebSocket(url);
    socketRef.current = socket;

    socket.onopen = () => setStatus("CONNECTED");
    socket.onclose = () => {
      if (socketRef.current === socket) {
        socketRef.current = null;
      }
      setStatus("DISCONNECTED");
    };
    socket.onerror = () => setStatus("DISCONNECTED");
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

    return () => {
      socketRef.current = null;
      socket.close();
    };
  }, [projectId, token]);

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
