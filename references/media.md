# Media request routing

Infer the Telegram method from the user's plain-language request. Ask a question only when the choice changes the visible result, such as whether a large image should appear as a photo or remain an original downloadable file. Before coding, recheck the current [Bot API methods](https://core.telegram.org/bots/api), because method constraints can change.

| User asks for | Start with | Important behavior |
|---|---|---|
| A picture shown in chat | `sendPhoto` | Telegram treats it as a photo and may resize or recompress it. Supports a caption. |
| Original image or file quality | `sendDocument` | Sends a downloadable file without photo rendering or photo-style recompression. Supports a caption. |
| A playable video | `sendVideo` | Supports a caption. Use `sendDocument` when preserving the upload as a file matters more than inline playback. |
| An animation or GIF-like item | `sendAnimation` | Supports a caption. Check the current accepted formats and size. |
| Music or an audio file | `sendAudio` | Music-player metadata is available for audio. Supports a caption. |
| A voice recording | `sendVoice` | Voice-message presentation. Supports a caption. |
| A round video message | `sendVideoNote` | No caption parameter. Current docs cap video notes at one minute and do not allow URL-based sending. |
| A sticker | `sendSticker` | No caption. Use `sendMessage` for explanatory text beside it. |
| Several photos or videos together | `sendMediaGroup` | Use 2–10 compatible media items. Audio items must be grouped with audio, and documents with documents. Put shared context in a text message when album captions would be confusing. |
| A document or attachment | `sendDocument` | Keeps it as a file. It supports a caption and common document formats. |
| A link with a preview | `sendMessage` plus `link_preview_options` | Set preview behavior explicitly when the user requests a preview or wants it suppressed. |
| Structured text with images or buttons | `sendRichMessage` | Check the selected client/library's rich-message support and keep a classic fallback when compatibility matters. |
| A collage | Create an image asset, then send it with `sendPhoto` or `sendDocument` | The Bot API sends the result. It does not compose a collage for the bot. Use an image library only when the chosen runtime supports it. |
| A slideshow | Create a video, then use `sendVideo`, or send a 2–10 item media group | There is no separate slideshow method. For generated video, choose a runtime with the required media tools and include those system tools, such as FFmpeg, in deployment configuration. |

## Current documented transport limits

As checked on 2026-12-27, cloud Bot API `getFile` downloads are limited to 20 MB. Multipart uploads allow photos up to 10 MB and other files up to 50 MB. Sending media by URL allows photos up to 5 MB and other files up to 20 MB. A previously uploaded `file_id` has no file-size limit. The official local Bot API server allows unlimited downloads and uploads up to 2000 MB, accepts local file paths, and enables additional webhook settings. Album size is 2–10 items.

Use the cloud API for ordinary small bot media. When a request exceeds a cloud limit or needs local paths, select a host that can run a local Bot API server and explain the additional operations work. Never silently route a local-path request to a serverless host. Confirm method-specific MIME, duration, caption, and format constraints from the official page for the selected method.

## User-owned files and safe delivery

- Use Telegram `file_id` for reuse when possible. It avoids downloading and re-uploading the file.
- For downloads, use Telegram-provided file identifiers and a private data directory. Do not use a user's filename as a path. Generate a safe local name, cap bytes and processing time, and validate the actual file type.
- Add malware scanning only when the product and host can support it. Do not claim a file is safe just because its extension looks familiar.
- Set retention and deletion behavior for uploaded content. Avoid logging sensitive file URLs or bot-token URLs.
- Use bounded batches and progress updates for multiple files. Respect Telegram `retry_after` and handle partial failures without duplicate sends.
- Ask before installing FFmpeg or another dependency on the user's machine. Add it to the Docker image or deployment build when the project needs it.
