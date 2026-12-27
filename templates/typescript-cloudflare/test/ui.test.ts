import { describe, expect, it } from "vitest";
import { replyKeyboardMarkup, sendEphemeralCallback, shopRichMessage, validateRichMessage } from "../src/ui.js";

describe("rich-message and keyboard helpers", () => {
  it("builds a rich message with semantic success and danger buttons", () => {
    const message = shopRichMessage();
    expect(validateRichMessage(message)).toEqual([]);
    expect(message.blocks?.[2]).toMatchObject({
      type: "buttons",
      buttons: [
        { text: "Details", style: "primary", callback_data: "details" },
        { text: "Buy", style: "success", callback_data: "buy:1" },
        { text: "Cancel", style: "danger", callback_data: "cancel" },
        { text: "More", style: "link", callback_data: "more" },
      ],
    });
  });

  it("builds a reply keyboard with a removal option", () => {
    expect(replyKeyboardMarkup()).toEqual({
      keyboard: [[{ text: "Catalog" }, { text: "Help" }], [{ text: "Hide keyboard" }]],
      resize_keyboard: true,
      one_time_keyboard: false,
    });
  });

  it("sends callback feedback through grammY's callback-linked ephemeral helper", async () => {
    const sendMessageEphemeralForCallback = async (callbackQueryId: string, text: string) => ({ callbackQueryId, text });
    await expect(sendEphemeralCallback({ sendMessageEphemeralForCallback }, "callback-1", "Saved"))
      .resolves.toEqual({ callbackQueryId: "callback-1", text: "Saved" });
  });

  it("rejects malformed button actions and unsupported styles", () => {
    const errors = validateRichMessage({
      blocks: [{
        type: "buttons",
        buttons: [
          { text: "Open", style: "link", url: "https://example.test", callback_data: "open" },
          { text: "Bad", style: "progressive", callback_data: "bad" },
        ],
      }],
    });
    expect(errors).toContain("Each rich button must have exactly one action");
    expect(errors).toContain("Unsupported rich button style: progressive");
  });

  it("enforces message byte, block, depth, media, callback, and table limits", () => {
    let nested: Record<string, unknown> = { type: "paragraph", text: "x" };
    for (let index = 0; index < 16; index += 1) {
      nested = { type: "details", summary: "More", blocks: [nested] };
    }
    const oversizedHtml = validateRichMessage({ html: String.fromCharCode(233).repeat(16_385) });
    expect(oversizedHtml.some((error) => error.includes("UTF-8 bytes"))).toBe(true);
    expect(validateRichMessage({ blocks: Array.from({ length: 501 }, () => ({ type: "paragraph", text: "x" })) })).toContain("Rich message exceeds 500 blocks");
    expect(validateRichMessage({ blocks: [nested] })).toContain("Rich message exceeds 16 nesting levels");
    expect(validateRichMessage({ html: "ok", media: Array.from({ length: 51 }, () => "file") })).toContain("Rich message exceeds 50 media attachments");
    expect(validateRichMessage({ blocks: [{ type: "table", cells: [[...Array(21).keys()]] }] })).toContain("Rich message tables cannot exceed 20 columns");
    const longCallback = validateRichMessage({ blocks: [{ type: "buttons", buttons: [{ text: "Bad", callback_data: String.fromCharCode(233).repeat(33) }] }] });
    expect(longCallback).toContain("Callback data must contain 1 to 64 UTF-8 bytes");
  });
});
