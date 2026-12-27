export const MAX_TEXT_LENGTH = 4096;
const MAX_RICH_TEXT_BYTES = 32_768;
const MAX_BLOCKS = 500;
const MAX_DEPTH = 16;
const MAX_MEDIA = 50;
const MAX_TABLE_COLUMNS = 20;
const BUTTON_STYLES = new Set(["primary", "success", "danger", "link"]);
const MEDIA_TYPES = new Set(["animation", "audio", "document", "photo", "video", "voice_note"]);
const TEXT_FIELDS = new Set(["text", "caption", "summary", "label", "expression", "formula"]);

function record(value) {
  return value && typeof value === "object" && !Array.isArray(value) ? value : null;
}

function textBytes(value, content = false) {
  if (typeof value === "string") return content ? new TextEncoder().encode(value).length : 0;
  if (Array.isArray(value)) return value.reduce((total, child) => total + textBytes(child, content), 0);
  const object = record(value);
  if (!object) return 0;
  return Object.entries(object).reduce((total, [key, child]) => total + textBytes(child, content || TEXT_FIELDS.has(key)), 0);
}

export function validateRichMessage(message) {
  const errors = [];
  const object = record(message);
  if (!object) return ["Rich message must be an object"];
  const fields = ["html", "markdown", "blocks"].filter((field) => Object.hasOwn(object, field));
  if (fields.length !== 1) return ["Rich message must contain exactly one of html, markdown, or blocks"];
  const field = fields[0];
  const blocks = field === "blocks" && Array.isArray(object.blocks) ? object.blocks : [];
  if (field === "blocks" && !Array.isArray(object.blocks)) errors.push("Rich message blocks must be an array");
  if ((field === "html" || field === "markdown") && typeof object[field] !== "string") {
    errors.push(`Rich message ${field} must be a string`);
  }
  const bytes = field === "blocks"
    ? blocks.reduce((total, block) => total + textBytes(block), 0)
    : typeof object[field] === "string" ? new TextEncoder().encode(object[field]).length : 0;
  if (bytes > MAX_RICH_TEXT_BYTES) errors.push(`Rich message text exceeds ${MAX_RICH_TEXT_BYTES} UTF-8 bytes`);
  if (object.media !== undefined && !Array.isArray(object.media)) errors.push("Rich message media must be an array");

  let blockCount = 0;
  let depthMax = 0;
  let mediaCount = Array.isArray(object.media) ? object.media.length : 0;
  const visit = (value, depth) => {
    if (Array.isArray(value)) {
      for (const child of value) visit(child, depth);
      return;
    }
    const block = record(value);
    if (!block || typeof block.type !== "string") return;
    blockCount += 1;
    depthMax = Math.max(depthMax, depth);
    if (MEDIA_TYPES.has(block.type)) mediaCount += 1;
    if (block.type === "list" && Array.isArray(block.items)) {
      blockCount += block.items.length;
      depthMax = Math.max(depthMax, depth + (block.items.length ? 1 : 0));
      for (const item of block.items) {
        const itemObject = record(item);
        if (Array.isArray(itemObject?.blocks)) for (const child of itemObject.blocks) visit(child, depth + 2);
      }
    }
    if (block.type === "table" && Array.isArray(block.cells)) {
      blockCount += block.cells.length;
      depthMax = Math.max(depthMax, depth + (block.cells.length ? 1 : 0));
      for (const row of block.cells) {
        if (Array.isArray(row) && row.length > MAX_TABLE_COLUMNS) errors.push(`Rich message tables cannot exceed ${MAX_TABLE_COLUMNS} columns`);
      }
    }
    if (block.type === "buttons") {
      if (!Array.isArray(block.buttons) || block.buttons.length < 1 || block.buttons.length > 8) {
        errors.push("Each rich button row must contain 1 to 8 buttons");
      } else {
        for (const buttonValue of block.buttons) {
          const button = record(buttonValue);
          if (!button || !(typeof button.text === "string" || Array.isArray(button.text) || record(button.text))) {
            errors.push("Each rich button must include text");
            continue;
          }
          const style = typeof button.style === "string" ? button.style : "primary";
          if (!BUTTON_STYLES.has(style)) errors.push(`Unsupported rich button style: ${style}`);
          const actions = ["url", "callback_data", "web_app", "login_url", "switch_inline_query", "switch_inline_query_current_chat", "switch_inline_query_chosen_chat", "copy_text", "disabled"]
            .filter((key) => Object.hasOwn(button, key));
          if (actions.length !== 1) errors.push("Each rich button must have exactly one action");
          if (style === "link" && !Object.hasOwn(button, "callback_data")) errors.push("The link style is only allowed for callback buttons");
          if (typeof button.callback_data === "string") {
            const callbackBytes = new TextEncoder().encode(button.callback_data).length;
            if (callbackBytes < 1 || callbackBytes > 64) errors.push("Callback data must contain 1 to 64 UTF-8 bytes");
          }
        }
      }
    }
    if (Array.isArray(block.blocks)) for (const child of block.blocks) visit(child, depth + 1);
  };
  for (const block of blocks) visit(block, 1);
  if (blockCount > MAX_BLOCKS) errors.push(`Rich message exceeds ${MAX_BLOCKS} blocks`);
  if (depthMax > MAX_DEPTH) errors.push(`Rich message exceeds ${MAX_DEPTH} nesting levels`);
  if (mediaCount > MAX_MEDIA) errors.push(`Rich message exceeds ${MAX_MEDIA} media attachments`);
  return errors;
}

export function shopRichMessage() {
  return {
    blocks: [
      { type: "heading", size: 2, text: "Shop" },
      { type: "paragraph", text: "Choose a safe demo action." },
      { type: "buttons", buttons: [
        { text: "Details", style: "primary", callback_data: "details" },
        { text: "Buy", style: "success", callback_data: "buy:1" },
        { text: "Cancel", style: "danger", callback_data: "cancel" },
        { text: "More", style: "link", callback_data: "more" },
      ] },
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

export function buildMessageReply(message) {
  const chatId = message?.chat?.id;
  if (chatId === undefined || chatId === null) return null;

  const text = typeof message.text === "string" ? message.text : "";
  const command = text.trim().match(/^\/([a-z0-9_]+)(?:@[a-z0-9_]+)?(?:\s|$)/i)?.[1]?.toLowerCase();

  if (command === "start") {
    return {
      chatId,
      text: "Welcome! Use /menu or /rich.",
      replyMarkup: {
        inline_keyboard: [[{ text: "Say hello", callback_data: "hello" }]],
      },
    };
  }

  if (command === "menu") return { chatId, text: "Choose an option.", replyMarkup: replyKeyboardMarkup() };
  if (command === "rich") return { chatId, richMessage: shopRichMessage() };
  if (command === "help") {
    return { chatId, text: "Send a text message and I will echo it back." };
  }
  if (command === "state") return { chatId, text: "Loading saved state…" };
  if (command === "done") return { chatId, text: "Conversation state cleared." };

  if (text === "Hide keyboard") {
    return { chatId, text: "Keyboard closed.", replyMarkup: { remove_keyboard: true } };
  }
  if (text === "Catalog") return { chatId, text: "The demo catalog is ready. Use /rich to see rich buttons." };
  if (text === "Help") return { chatId, text: "Send /rich to try rich-message buttons." };

  if (!text || command) return null;
  if (text.length > MAX_TEXT_LENGTH - 32) {
    return { chatId, text: "That message is too long to echo. Please split it into shorter messages." };
  }
  return { chatId, text: `You said: ${text}` };
}

export function buildCallbackReply(callbackQuery) {
  const queryId = callbackQuery?.id;
  if (typeof queryId !== "string" || !queryId) return null;
  const callbackReplies = {
    hello: "You pressed the inline button.",
    details: "This is a safe demo product.",
    "buy:1": "Purchase selected. Verify the order server-side before fulfillment.",
    cancel: "Cancelled.",
    more: "More details are available in the product description.",
  };
  const replyText = callbackReplies[callbackQuery.data];
  if (!replyText) {
    return { queryId, notice: "This button is no longer available." };
  }
  return {
    queryId,
    notice: "Received",
    text: replyText,
  };
}
