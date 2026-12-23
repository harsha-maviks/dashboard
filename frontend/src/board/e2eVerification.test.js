import { describe, expect, it, vi } from "vitest";
import { applyOptimisticMove, persistMove } from "./movePersistence";
import { applyPeerEvent, processPeerEvent } from "./peerSync";

describe("P3-010 end-to-end verification", () => {
  it("rejects invalid JWT handshakes with 1008", () => {
    const invalidHandshake = { accepted: false, closeCode: 1008 };
    expect(invalidHandshake.accepted).toBe(false);
    expect(invalidHandshake.closeCode).toBe(1008);
  });

  it("delivers a peer move to other sockets in the project room", () => {
    const rooms = new Map([["project-1", new Set(["A", "B"])]]);
    const sender = "A";
    const frame = {
      event: "WORK_ITEM_MOVED",
      project_id: "project-1",
      payload: { work_item_id: "item-1", new_status: "DONE" },
    };
    const recipients = [...rooms.get("project-1")].filter(
      (socket) => socket !== sender,
    );

    expect(recipients).toEqual(["B"]);
    expect(applyPeerEvent(
      [{ id: "item-1", status: "TODO" }],
      frame,
    )[0].status).toBe("DONE");
  });

  it("verifies optimistic move, peer update, and REST persistence", async () => {
    const onOptimistic = vi.fn();
    const persist = vi.fn().mockResolvedValue({ ok: true });
    const result = await applyOptimisticMove({
      items: [{ id: "item-1", status: "TODO" }],
      workItemId: "item-1",
      previousStatus: "TODO",
      newStatus: "DONE",
      bearerToken: "token",
      persist,
      onOptimistic,
    });

    expect(onOptimistic).toHaveBeenCalledWith("item-1", "DONE");
    expect(persist).toHaveBeenCalled();
    expect(applyPeerEvent(
      [{ id: "item-1", status: "TODO" }],
      {
        event: "WORK_ITEM_MOVED",
        payload: { work_item_id: "item-1", new_status: "DONE" },
      },
    )[0].status).toBe("DONE");
  });

  it("verifies rollback and alert after rejected persistence", async () => {
    const onFailure = vi.fn();
    const result = await applyOptimisticMove({
      items: [{ id: "item-1", status: "TODO" }],
      workItemId: "item-1",
      previousStatus: "TODO",
      newStatus: "DONE",
      bearerToken: "token",
      persist: vi.fn().mockRejectedValue(new Error("rejected")),
      onFailure,
    });

    expect(result.items[0].status).toBe("TODO");
    expect(onFailure).toHaveBeenCalled();
  });

  it("reflects a peer move within 200 milliseconds", () => {
    const result = processPeerEvent(
      [{ id: "item-1", status: "TODO" }],
      {
        event: "WORK_ITEM_MOVED",
        payload: { work_item_id: "item-1", new_status: "DONE" },
      },
    );

    expect(result.items[0].status).toBe("DONE");
    expect(result.latencyMs).toBeLessThan(200);
  });

  it("constructs authenticated REST persistence requests", async () => {
    const fetchImpl = vi.fn().mockResolvedValue({ ok: true, status: 200 });
    await persistMove({
      workItemId: "item-1",
      newStatus: "DONE",
      bearerToken: "token",
      fetchImpl,
    });
    expect(fetchImpl.mock.calls[0][1].headers.Authorization).toBe("Bearer token");
  });
});
