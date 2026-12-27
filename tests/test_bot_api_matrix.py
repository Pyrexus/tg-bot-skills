import csv
import json
import unittest
from collections import Counter

from scripts import generate_bot_api_matrix as matrix


class MatrixTests(unittest.TestCase):
    def test_identifier_links_override_prose(self):
        source = """
        [webhooks](/bots/api/methods/setwebhook.md)
        [setWebhook](/bots/api/methods/setwebhook.md)
        [video](/bots/api/types/video.md)
        [Video](/bots/api/types/video.md)
        """
        self.assertEqual(matrix.linked_items(source, "methods"), [("setWebhook", "setwebhook")])
        self.assertEqual(matrix.linked_items(source, "types"), [("Video", "video")])
        with self.assertRaises(ValueError):
            matrix.linked_items("[photo](/bots/api/types/photosize.md)", "types")

    def test_partial_indexes_fail_before_publication(self):
        html = "".join(f'<h4><a href="#">x</a>{name}</h4>'
                       for name in ("sendMessage", "sendRichMessage", "RichMessage"))
        methods = [("sendMessage", "sendmessage")]
        types = [("RichMessage", "richmessage")]
        with self.assertRaises(ValueError):
            matrix.verify_inventory(html, methods, types)
        matrix.verify_inventory(html, methods + [("sendRichMessage", "sendrichmessage")], types)

    def test_changed_existing_items_and_unnumbered_releases(self):
        versions = matrix.changelog_versions("""
        **Bot API 10.5**
        - Added the method [setMySettings](/bots/api/methods/setmysettings.md).
        - Split out the class [BotFullInfo](/bots/api/types/botfullinfo.md) from the class [User](/bots/api/types/user.md).
        - Added a field to [getMe](/bots/api/methods/getme.md).
        - Added the method [typo](/bots/api/methods/wrong.md).
#### First release
        - Added the method [sendVoice](/bots/api/methods/sendvoice.md).
        """)
        self.assertEqual(versions, {"methods:setmysettings": "10.5", "types:botfullinfo": "10.5"})

    def test_grouped_introductions_and_update_fields(self):
        changelog = """
        **Bot API 10.3**
        - Added updates about a stop, represented by the class [MessageGenerationStopped](/bots/api/types/messagegenerationstopped.md) and the field *stopped_message_generation* in the class [Update](/bots/api/types/update.md).
        **Bot API 7.0**
        - Added updates about boosts, represented by the classes [ChatBoostUpdated](/bots/api/types/chatboostupdated.md) and [ChatBoostRemoved](/bots/api/types/chatboostremoved.md) and the fields *chat_boost* and *removed_chat_boost* in the class [Update](/bots/api/types/update.md).
        """
        self.assertEqual(matrix.update_field_versions(changelog), {
            "stopped_message_generation": "10.3", "chat_boost": "7.0", "removed_chat_boost": "7.0",
        })
        self.assertEqual(matrix.changelog_versions(changelog), {
            "types:messagegenerationstopped": "10.3", "types:chatboostupdated": "7.0",
            "types:chatboostremoved": "7.0",
        })

    def test_generated_snapshot_consistency(self):
        snapshot = json.loads(matrix.OUT_JSON.read_text(encoding="utf-8"))
        rows = snapshot["rows"]
        versions = {(row["category"], row["name"]): row["introduced_version"] for row in rows}
        self.assertEqual(len(versions), len(rows))
        self.assertEqual(versions["update_field", "stopped_message_generation"], "10.3")
        self.assertEqual(versions["method", "sendRichMessageDraft"], "10.1")
        self.assertEqual(versions["type", "BotFullInfo"], "10.5")
        self.assertEqual(versions["type", "RichBlockExpandableBlockQuotation"], "10.3")
        self.assertEqual(versions["method", "getMe"], "unresolved from changelog")
        unresolved = [row for row in rows if row["introduced_version"] == "unresolved from changelog"]
        self.assertEqual(Counter(row["version_gap"] for row in unresolved), snapshot["version_gaps"])
        libraries = json.loads(matrix.SUPPORT_JSON.read_text(encoding="utf-8"))["libraries"]
        with matrix.OUT_CSV.open(encoding="utf-8-sig", newline="") as handle:
            for record, row in zip(csv.DictReader(handle), rows, strict=True):
                self.assertEqual(set(row["library_support"]), {lib["id"] for lib in libraries})
                self.assertEqual(record, {
                    "category": row["category"], "name": row["name"],
                    "introduced_version": row["introduced_version"], **row["library_support"],
                })
