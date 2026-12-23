export const BOARD_COLUMNS = [
  { status: "TODO", title: "To Do" },
  { status: "IN_PROGRESS", title: "In Progress" },
  { status: "IN_REVIEW", title: "In Review" },
  { status: "DONE", title: "Done" },
];

export function itemsByStatus(items) {
  return BOARD_COLUMNS.reduce((columns, column) => {
    columns[column.status] = items
      .filter((item) => item.status === column.status)
      .sort((a, b) => (a.position ?? 0) - (b.position ?? 0));
    return columns;
  }, {});
}

export function moveItem(items, itemId, destinationStatus, destinationIndex) {
  const source = items.find((item) => item.id === itemId);
  if (!source || !BOARD_COLUMNS.some((column) => column.status === destinationStatus)) {
    return null;
  }

  const sourceIndex = items
    .filter((item) => item.status === source.status)
    .sort((a, b) => (a.position ?? 0) - (b.position ?? 0))
    .findIndex((item) => item.id === itemId);
  const unchanged =
    source.status === destinationStatus &&
    sourceIndex === destinationIndex;
  if (unchanged) return null;

  const next = items.map((item) => ({ ...item }));
  const moved = next.find((item) => item.id === itemId);
  const previousStatus = moved.status;
  const destinationItems = next
    .filter(
      (item) => item.status === destinationStatus && item.id !== itemId,
    )
    .sort((a, b) => (a.position ?? 0) - (b.position ?? 0));
  const boundedIndex = Math.max(
    0,
    Math.min(destinationIndex, destinationItems.length),
  );

  moved.status = destinationStatus;
  for (let index = 0; index < destinationItems.length; index += 1) {
    const item = destinationItems[index];
    item.position =
      index >= boundedIndex ? index + 1 : index;
  }
  moved.position = boundedIndex;

  next
    .filter((item) => item.status === previousStatus && item.id !== itemId)
    .sort((a, b) => (a.position ?? 0) - (b.position ?? 0))
    .forEach((item, index) => {
      item.position = index;
    });

  return {
    items: next,
    move: {
      work_item_id: itemId,
      previous_status: previousStatus,
      new_status: destinationStatus,
      new_position: boundedIndex,
    },
  };
}
