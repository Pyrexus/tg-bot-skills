export const MAX_DRAFT_UPDATES = 3;
export const MAX_STREAMED_TEXT_LENGTH = 2_000;

export type DraftSender = (text: string) => Promise<unknown>;

export async function sendBoundedDrafts(
  chunks: readonly string[],
  sendDraft: DraftSender,
): Promise<string> {
  let text = "";
  let updates = 0;

  for (const chunk of chunks) {
    if (updates >= MAX_DRAFT_UPDATES || text.length >= MAX_STREAMED_TEXT_LENGTH) break;
    const remaining = MAX_STREAMED_TEXT_LENGTH - text.length;
    text += chunk.slice(0, remaining);
    await sendDraft(text);
    updates += 1;
  }

  return text;
}
