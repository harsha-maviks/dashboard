export async function persistMove({
  workItemId,
  newStatus,
  bearerToken,
  baseUrl = "",
  fetchImpl = fetch,
}) {
  const response = await fetchImpl(
    `${baseUrl}/api/v1/work-items/${encodeURIComponent(workItemId)}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${bearerToken}`,
      },
      body: JSON.stringify({ status: newStatus }),
    },
  );

  if (!response.ok) {
    throw new Error(`Move persistence failed (${response.status})`);
  }
  return response;
}

export async function applyOptimisticMove({
  items,
  workItemId,
  previousStatus,
  newStatus,
  bearerToken,
  persist = persistMove,
  onOptimistic,
  onSettled,
  onFailure,
}) {
  onOptimistic?.(workItemId, newStatus);

  try {
    await persist({
      workItemId,
      newStatus,
      bearerToken,
    });
    onSettled?.(workItemId, newStatus);
    return { succeeded: true, items };
  } catch (error) {
    onOptimistic?.(workItemId, previousStatus);
    onFailure?.(error);
    return {
      succeeded: false,
      items: items.map((item) =>
        item.id === workItemId ? { ...item, status: previousStatus } : item,
      ),
    };
  }
}
