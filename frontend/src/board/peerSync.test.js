import { describe, expect, it } from "vitest";
import { applyPeerEvent, processPeerEvent } from "./peerSync";

const items = [
  { id: "1", title: "One", status: "TODO", position: 0 },
  { id: "2", title: "Two", status: "IN_PROGRESS", position: 0 },
  { id: "3", title: "Three", status: "DONE", position: 0 },
];

describe("P3-008 peer board synchronization", () => {
  it("applies a peer work item move without replacing unrelated items", () => {
    const next = applyPeerEvent(items, {
      event: "WORK_ITEM_MOVED",
      payload: {
        work_item_id: "1",
        new_status: "DONE",
        new_position: 1,
      },
    });

    expect(next[0]).toEqual({
      id: "1",
      title: "One",
      status: "DONE",
      position: 1,
    });
    expect(next[1]).toEqual(items[1]);
    expect(next[2]).toEqual(items[2]);
  });

  it("processes peer moves within the target latency", () => {
    const result = processPeerEvent(items, {
      event: "WORK_ITEM_MOVED",
      payload: {
        work_item_id: "2",
        new_status: "IN_REVIEW",
        new_position: 0,
      },
    });

    expect(result.items[1].status).toBe("IN_REVIEW");
    expect(result.latencyMs).toBeLessThan(200);
  });

  it("ignores unsupported event types", () => {
    expect(
      applyPeerEvent(items, {
        event: "WORK_ITEM_UPDATED",
        payload: { work_item_id: "1" },
      }),
    ).toBe(items);
  });

  it("handles PONG without changing board state", () => {
    expect(applyPeerEvent(items, { event: "PONG" })).toBe(items);
  });

  it("preserves items not referenced by a move", () => {
    const next = applyPeerEvent(items, {
      event: "WORK_ITEM_MOVED",
      payload: {
        work_item_id: "1",
        new_status: "IN_REVIEW",
        new_position: 2,
      },
    });

    expect(next.filter((item) => item.id !== "1")).toEqual(
      items.filter((item) => item.id !== "1"),
    );
  });
});
