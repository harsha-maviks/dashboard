import { describe, expect, it, vi } from "vitest";
import { applyOptimisticMove, persistMove } from "./movePersistence";

describe("P3-009 move persistence", () => {
  it("PATCHes the work item with bearer authentication", async () => {
    const fetchImpl = vi.fn().mockResolvedValue({ ok: true, status: 200 });

    await persistMove({
      workItemId: "item-1",
      newStatus: "DONE",
      bearerToken: "secret",
      fetchImpl,
    });

    expect(fetchImpl).toHaveBeenCalledWith(
      "/api/v1/work-items/item-1",
      expect.objectContaining({
        method: "PATCH",
        headers: expect.objectContaining({
          Authorization: "Bearer secret",
        }),
        body: JSON.stringify({ status: "DONE" }),
      }),
    );
  });

  it("rolls back to source status and alerts on failure", async () => {
    const onOptimistic = vi.fn();
    const onFailure = vi.fn();
    const items = [{ id: "item-1", status: "DONE" }];

    const result = await applyOptimisticMove({
      items,
      workItemId: "item-1",
      previousStatus: "TODO",
      newStatus: "DONE",
      bearerToken: "token",
      persist: vi.fn().mockRejectedValue(new Error("rejected")),
      onOptimistic,
      onFailure,
    });

    expect(onOptimistic.mock.calls).toEqual([
      ["item-1", "DONE"],
      ["item-1", "TODO"],
    ]);
    expect(result.items[0].status).toBe("TODO");
    expect(onFailure).toHaveBeenCalled();
  });

  it("does not report success until persistence resolves", async () => {
    let resolvePersist;
    const persist = vi.fn(
      () =>
        new Promise((resolve) => {
          resolvePersist = resolve;
        }),
    );
    const onSettled = vi.fn();
    const operation = applyOptimisticMove({
      items: [{ id: "item-1", status: "TODO" }],
      workItemId: "item-1",
      previousStatus: "TODO",
      newStatus: "DONE",
      bearerToken: "token",
      persist,
      onSettled,
    });

    expect(onSettled).not.toHaveBeenCalled();
    resolvePersist({ ok: true });
    await operation;
    expect(onSettled).toHaveBeenCalledWith("item-1", "DONE");
  });

  it("keeps database source authoritative by rolling back rejected move", async () => {
    const result = await applyOptimisticMove({
      items: [{ id: "item-1", status: "TODO" }],
      workItemId: "item-1",
      previousStatus: "TODO",
      newStatus: "INVALID_STATUS",
      bearerToken: "token",
      persist: vi.fn().mockRejectedValue(new Error("workflow rejected")),
    });

    expect(result.succeeded).toBe(false);
    expect(result.items[0].status).toBe("TODO");
  });
});
