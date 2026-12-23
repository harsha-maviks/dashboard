import React from "react";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import ScrumBoard from "./ScrumBoard";
import { itemsByStatus, moveItem } from "./boardState";

const items = [
  { id: "1", title: "First", status: "TODO", position: 0 },
  { id: "2", title: "Second", status: "IN_PROGRESS", position: 0 },
  { id: "3", title: "Third", status: "IN_REVIEW", position: 0 },
  { id: "4", title: "Fourth", status: "DONE", position: 0 },
];

afterEach(() => cleanup());

describe("P3-007 Scrum board", () => {
  it("renders all supported columns and matching items", () => {
    render(<ScrumBoard items={items} connectionStatus="CONNECTED" />);

    expect(screen.getByLabelText("To Do").textContent).toContain("First");
    expect(screen.getByLabelText("In Progress").textContent).toContain("Second");
    expect(screen.getByLabelText("In Review").textContent).toContain("Third");
    expect(screen.getByLabelText("Done").textContent).toContain("Fourth");
  });

  it("applies an optimistic move and emits move details", () => {
    const result = moveItem(items, "1", "DONE", 0);
    expect(result.move).toEqual({
      work_item_id: "1",
      previous_status: "TODO",
      new_status: "DONE",
      new_position: 0,
    });
    expect(itemsByStatus(result.items).DONE).toContainEqual(
      expect.objectContaining({ id: "1", status: "DONE", position: 0 }),
    );
  });

  it("ignores unchanged drops", () => {
    expect(moveItem(items, "1", "TODO", 0)).toBeNull();
  });

  it("ignores drops outside a valid destination", () => {
    expect(moveItem(items, "missing", "DONE", 0)).toBeNull();
  });

  it("broadcasts accepted local moves", () => {
    const onMove = vi.fn();
    const sendMessage = vi.fn();
    render(
      <ScrumBoard
        items={items}
        connectionStatus="CONNECTED"
        onMove={onMove}
        sendMessage={sendMessage}
      />,
    );
    const card = screen.getByText("First");
    const destination = screen.getByTestId("column-DONE");
    destination.dataset.destinationIndex = "0";

    fireEvent.dragStart(card, {
      dataTransfer: {
        setData: vi.fn(),
        getData: () => "1",
      },
    });
    fireEvent.drop(destination, {
      dataTransfer: {
        getData: () => "1",
      },
    });

    expect(onMove).toHaveBeenCalledWith({
      work_item_id: "1",
      previous_status: "TODO",
      new_status: "DONE",
      new_position: 0,
    });
    expect(sendMessage).toHaveBeenCalledWith("WORK_ITEM_MOVED", {
      work_item_id: "1",
      previous_status: "TODO",
      new_status: "DONE",
      new_position: 0,
    });
  });

  it("renders the current WebSocket status", () => {
    render(<ScrumBoard items={items} connectionStatus="RECONNECTING" />);
    expect(screen.getByTestId("connection-status").textContent).toContain(
      "RECONNECTING",
    );
  });
});
