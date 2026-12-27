const CONVERSATION_TTL_SECONDS = 7 * 24 * 60 * 60;
const CATALOG_CACHE_TTL_SECONDS = 5 * 60;

function conversationKey(chatId) {
  if (!Number.isSafeInteger(chatId)) throw new TypeError("chatId must be a safe integer");
  return `flow:${chatId}`;
}

export async function saveConversationStep(kvStore, chatId, step) {
  if (!new Set(["idle", "awaiting_choice"]).has(step)) {
    throw new TypeError("Unsupported conversation step");
  }
  await kvStore.set(conversationKey(chatId), { step }, { ttl: CONVERSATION_TTL_SECONDS });
}

export async function readConversationStep(kvStore, chatId) {
  // This explicit user request needs the latest result from a prior write.
  const state = await kvStore.get(conversationKey(chatId), { consistent: true });
  return state?.step === "awaiting_choice" ? "awaiting_choice" : "idle";
}

export async function getCatalog(cacheStore, loadCatalog) {
  const key = "catalog:demo:v1";
  const cached = await cacheStore.get(key);
  if (cached !== null) return cached;
  const catalog = await loadCatalog();
  await cacheStore.set(key, catalog, { ttl: CATALOG_CACHE_TTL_SECONDS });
  return catalog;
}
