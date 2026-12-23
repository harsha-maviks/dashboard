import React from "react";
import { BOARD_COLUMNS, itemsByStatus, moveItem } from "./boardState";

export default function ScrumBoard({
  items,
  connectionStatus,
  onMove,
  sendMessage,
  onInvalidDrop,
}) {
  const columns = itemsByStatus(items);

  const handleDrop = (event, destinationStatus) => {
    event.preventDefault();
    const itemId = event.dataTransfer.getData("text/work-item-id");
    const destinationIndex = Number(
      event.currentTarget.dataset.destinationIndex ?? 0,
    );
    if (!itemId || !Number.isFinite(destinationIndex)) {
      onInvalidDrop?.();
      return;
    }

    const result = moveItem(items, itemId, destinationStatus, destinationIndex);
    if (!result) {
      onInvalidDrop?.();
      return;
    }
    onMove?.(result.move);
    sendMessage?.("WORK_ITEM_MOVED", result.move);
  };

  return (
    <section aria-label="Scrum board">
      <div
        data-testid="connection-status"
        role="status"
        aria-label={`WebSocket status: ${connectionStatus}`}
      >
        {connectionStatus}
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)" }}>
        {BOARD_COLUMNS.map((column) => (
          <section
            key={column.status}
            aria-label={column.title}
            onDragOver={(event) => event.preventDefault()}
            onDrop={(event) => handleDrop(event, column.status)}
            data-testid={`column-${column.status}`}
          >
            <h2>{column.title}</h2>
            {(columns[column.status] ?? []).map((item) => (
              <article
                key={item.id}
                draggable
                onDragStart={(event) => {
                  event.dataTransfer.setData("text/work-item-id", item.id);
                }}
              >
                {item.title}
              </article>
            ))}
          </section>
        ))}
      </div>
    </section>
  );
}
