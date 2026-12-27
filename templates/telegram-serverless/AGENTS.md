# Telegram Serverless project notes

- Runtime code is plain JavaScript under `tgcloud/` and can import only Telegram's `sdk` modules or project-local modules.
- Relative imports inside `tgcloud/` must include the `.js` extension.
- Do not add runtime npm dependencies, filesystem access, timers, or direct network clients. Use the documented platform SDK.
- Keep Bot API tokens and the separate Telegram Serverless CLI token out of source control.
- Schema changes require both `tgcloud push` and the separate `tgcloud migrate` command.
- Run `npm test` before committing. `tgcloud run` exercises real Telegram platform services and requires explicit credentials.
