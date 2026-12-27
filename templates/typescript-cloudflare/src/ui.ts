import type { InputRichMessage } from "grammy/types";

const MAX_TEXT_BYTES = 32_768;
const MAX_BLOCKS = 500;
const MAX_DEPTH = 16;
const MAX_MEDIA = 50;
const MAX_TABLE_COLUMNS = 20;
const BUTTON_STYLES = new Set(["primary", "success", "danger", "link"]);
const MEDIA_BLOCK_TYPES = new Set(["animation", "audio", "document", "photo", "video", "voice_note"]);
const CONTENT_FIELDS = new Set(["text", "caption", "summary", "label", "expression", "formula"]);

type RecordValue = Record<string, unknown>;

export interface EphemeralMessageApi {
  sendMessageEphemeralForCallback(callbackQueryId: string, text: string): Promise<unknown>;
}

export function sendEphemeralCallback(
  api: EphemeralMessageApi,
  callbackQueryId: string,
  text: string,
): Promise<unknown> {
  return api.sendMessageEphemeralForCallback(callbackQueryId, text);
}

function asRecord(value: unknown): RecordValue | undefined {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? value as RecordValue
    : undefined;
}

function visibleTextBytes(value: unknown, content = false): number {
  if (typeof value === "string") return content ? new TextEncoder().encode(value).length : 0;
  if (Array.isArray(value)) return value.reduce((total, child) => total + visibleTextBytes(child, content), 0);
  const record = asRecord(value);
  if (!record) return 0;
  return Object.entries(record).reduce(
    (total, [key, child]) => total + visibleTextBytes(child, content || CONTENT_FIELDS.has(key)),
    0,
  );
}

/** Check common documented structure and bounds. Telegram validates the full schema. */
export function validateRichMessage(message: unknown): string[] {
  const errors: string[] = [];
  const raw = asRecord(message);
  if (!raw) return ["Rich message must be an object"];
  const fields = ["html", "markdown", "blocks"].filter((field) => field in raw);
  if (fields.length !== 1) return ["Rich message must contain exactly one of html, markdown, or blocks"];

  const content = fields[0];
  const blocks = content === "blocks" && Array.isArray(raw.blocks) ? raw.blocks : [];
  const textBytes = content === "blocks"
    ? blocks.reduce((total, block) => total + visibleTextBytes(block), 0)
    : typeof raw[content] === "string" ? new TextEncoder().encode(raw[content] as string).length : 0;
  if (textBytes > MAX_TEXT_BYTES) errors.push(`Rich message text exceeds ${MAX_TEXT_BYTES} UTF-8 bytes`);
  if (content === "blocks" && !Array.isArray(raw.blocks)) errors.push("Rich message blocks must be an array");

  let blockCount = 0;
  let mediaCount = Array.isArray(raw.media) ? raw.media.length : 0;
  let maxDepth = 0;
  const visit = (value: unknown, depth: number): void => {
    if (Array.isArray(value)) {
      for (const child of value) visit(child, depth);
      return;
    }
    const block = asRecord(value);
    if (!block || typeof block.type !== "string") return;
    blockCount += 1;
    maxDepth = Math.max(maxDepth, depth);
    if (MEDIA_BLOCK_TYPES.has(block.type)) mediaCount += 1;
    if (block.type === "list" && Array.isArray(block.items)) {
      blockCount += block.items.length;
      maxDepth = Math.max(maxDepth, depth + (block.items.length ? 1 : 0));
      for (const item of block.items) {
        const itemRecord = asRecord(item);
        if (itemRecord && Array.isArray(itemRecord.blocks)) {
          for (const child of itemRecord.blocks) visit(child, depth + 2);
        }
      }
    }
    if (block.type === "table" && Array.isArray(block.cells)) {
      blockCount += block.cells.length;
      maxDepth = Math.max(maxDepth, depth + (block.cells.length ? 1 : 0));
      for (const row of block.cells) {
        if (Array.isArray(row) && row.length > MAX_TABLE_COLUMNS) {
          errors.push(`Rich message tables cannot exceed ${MAX_TABLE_COLUMNS} columns`);
        }
      }
    }
    if (block.type === "buttons" && Array.isArray(block.buttons)) {
      if (block.buttons.length < 1 || block.buttons.length > 8) errors.push("Each rich button row must contain 1 to 8 buttons");
      for (const buttonValue of block.buttons) {
        const button = asRecord(buttonValue);
        if (!button || !(typeof button.text === "string" || Array.isArray(button.text) || asRecord(button.text))) {
          errors.push("Each rich button must include text");
          continue;
        }
        const style = typeof button.style === "string" ? button.style : "primary";
        if (!BUTTON_STYLES.has(style)) errors.push(`Unsupported rich button style: ${style}`);
        const actions = ["url", "callback_data", "web_app", "login_url", "switch_inline_query", "switch_inline_query_current_chat", "switch_inline_query_chosen_chat", "copy_text", "disabled"]
          .filter((key) => key in button);
        if (actions.length !== 1) errors.push("Each rich button must have exactly one action");
        if (style === "link" && !("callback_data" in button)) errors.push("The link style is only allowed for callback buttons");
        if (typeof button.callback_data === "string") {
          const bytes = new TextEncoder().encode(button.callback_data).length;
          if (bytes < 1 || bytes > 64) errors.push("Callback data must contain 1 to 64 UTF-8 bytes");
        }
      }
    }
    if (Array.isArray(block.blocks)) for (const child of block.blocks) visit(child, depth + 1);
  };
  for (const block of blocks) visit(block, 1);
  if (blockCount > MAX_BLOCKS) errors.push(`Rich message exceeds ${MAX_BLOCKS} blocks`);
  if (maxDepth > MAX_DEPTH) errors.push(`Rich message exceeds ${MAX_DEPTH} nesting levels`);
  if (mediaCount > MAX_MEDIA) errors.push(`Rich message exceeds ${MAX_MEDIA} media attachments`);
  return errors;
}

export function shopRichMessage(): InputRichMessage {
  return {
    blocks: [
      { type: "heading", size: 2, text: "Shop" },
      { type: "paragraph", text: "Choose a safe demo action." },
      {
        type: "buttons",
        buttons: [
          { text: "Details", style: "primary", callback_data: "details" },
          { text: "Buy", style: "success", callback_data: "buy:1" },
          { text: "Cancel", style: "danger", callback_data: "cancel" },
          { text: "More", style: "link", callback_data: "more" },
        ],
      },
    ],
  };
}

export function replyKeyboardMarkup() {
  return {
    keyboard: [[{ text: "Catalog" }, { text: "Help" }], [{ text: "Hide keyboard" }]],
    resize_keyboard: true,
    one_time_keyboard: false,
  };
}
