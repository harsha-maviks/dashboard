export function applyPeerEvent(items, frame) {
  if (!frame || typeof frame !== "object") return items;
  if (frame.event === "PONG") return items;
  if (frame.event !== "WORK_ITEM_MOVED") return items;

  const payload = frame.payload;
  if (!payload || !payload.work_item_id) return items;
  const index = items.findIndex((item) => item.id === payload.work_item_id);
  if (index === -1) return items;

  return items.map((item, itemIndex) =>
    itemIndex === index
      ? {
          ...item,
          status: payload.new_status,
          position: payload.new_position ?? item.position,
        }
      : item,
  );
}

export function processPeerEvent(items, frame) {
  const startedAt = performance.now();
  const nextItems = applyPeerEvent(items, frame);
  return {
    items: nextItems,
    latencyMs: performance.now() - startedAt,
  };
}
