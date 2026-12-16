"""Offline tests for the WorkBuddy publisher's editing and approved-draft contracts."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/workbuddy-wechat-mp-publisher/scripts"
sys.path.insert(0, str(SCRIPTS))

import pipeline
import wx_publish


class PublisherTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workdir = Path(temporary.name)
        self.image = self.workdir / "photo.png"
        Image.new("RGB", (20, 20), "red").save(self.image)
        self.args = dict(text="今天去公园。", image_paths=[str(self.image)], scene="daily",
                         profile={}, quality="balanced", rewrite=False, workdir=self.workdir)
        self.account = "wx-test"
        self.client = mock.Mock(appid=self.account)
        self.client.upload_body_image.return_value = "https://mmbiz.qpic.cn/body"
        self.client.upload_cover.return_value = {"media_id": "cover"}
        self.client.add_draft.return_value = "draft"
        self.client.get_draft.side_effect = lambda mid: {
            "news_item": [self.client.add_draft.call_args.args[0]]
        }
        remote = mock.patch.object(pipeline.images_mod, "verify_remote", return_value={
            "cdn_px": "20x20", "cdn_bytes": 100, "lossless": False, "reason": "simulated"
        })
        remote.start()
        self.addCleanup(remote.stop)

    def test_low_voice_score_does_not_authorize_an_external_call(self):
        diagnose = pipeline.voice.diagnose

        def low_score(*args):
            return {**diagnose(*args), "recommend": "rewrite"}

        with mock.patch.object(pipeline.voice, "diagnose", side_effect=low_score), \
             mock.patch.object(pipeline.llm, "available", return_value=True), \
             mock.patch.object(pipeline.llm, "complete") as model, \
             mock.patch.object(pipeline.rewrite_mod, "run") as revise:
            pv = pipeline.preview(**self.args)
            self.assertIn(self.args["text"], pv["content_html"])
            with contextlib.redirect_stdout(io.StringIO()) as result:
                wx_publish.main(["voice", "--text", self.args["text"]])
            self.assertEqual(json.loads(result.getvalue())["recommend"], "rewrite")
            model.assert_not_called()
            revise.assert_not_called()

    def test_each_generated_revision_can_be_selected_without_regenerating(self):
        args = {**self.args, "rewrite": True, "account": self.account}
        with mock.patch.object(pipeline.llm, "available", return_value=True), \
             mock.patch.object(pipeline.llm, "_expand_llm") as expand:
            expand.side_effect = [
                {"blocks": [{"type": "p", "text": line}], "title": "同一标题", "digest": line,
                 "warnings": [], "source": "llm"}
                for line in ("作者确认的第一版。", "再次生成的第二版。")
            ]
            first = pipeline.preview(**args)
            second = pipeline.preview(**args)
            self.assertNotEqual(first["fingerprint"], second["fingerprint"])
            with self.assertRaises(pipeline.PipelineError):
                pipeline.draft(**args, client=self.client)
            self.client.upload_body_image.assert_not_called()
            result = pipeline.draft(**args, confirmed=first["fingerprint"], client=self.client)
            self.assertEqual(expand.call_count, 2)
        self.assertTrue(result["checks"]["text_match"])
        self.assertIn("作者确认的第一版。", self.client.add_draft.call_args.args[0]["content"])

    def test_force_new_needs_its_own_approval_and_retries_reuse_one_draft(self):
        args = {**self.args, "account": self.account}
        normal = pipeline.preview(**args)["fingerprint"]
        forced = pipeline.preview(**args, force_new=True)["fingerprint"]
        self.assertNotEqual(normal, forced)
        with self.assertRaises(pipeline.PipelineError):
            pipeline.draft(**args, force_new=True, confirmed=normal, client=self.client)
        self.client.upload_body_image.assert_not_called()
        self.client.add_draft.side_effect = ["original", "copy"]
        first = pipeline.draft(**args, confirmed=normal, client=self.client)
        copied = pipeline.draft(**args, force_new=True, confirmed=forced, client=self.client)
        retried = pipeline.draft(**args, force_new=True, confirmed=forced, client=self.client)
        self.assertEqual(first["media_id"], "original")
        self.assertEqual(copied["media_id"], retried["media_id"])
        self.assertEqual(copied["media_id"], "copy")
        self.assertTrue(retried["reused"])
        self.assertEqual(self.client.add_draft.call_count, 2)
        self.assertEqual(self.client.upload_body_image.call_count, 2)
        self.client.update_draft.assert_not_called()

    def test_upload_and_preview_use_the_same_image_bytes_when_original_is_replaced(self):
        second = self.workdir / "second.png"
        Image.new("RGB", (20, 20), "blue").save(second)
        args = {**self.args, "account": self.account, "image_paths": [str(self.image), str(second)],
                "cover": str(second)}
        pv = pipeline.preview(**args)
        original = second.read_bytes()
        cover = Path(pv["cover"])
        self.assertNotEqual(second, cover)
        self.assertEqual(original, cover.read_bytes())
        self.assertIn(cover.as_uri(), Path(pv["preview_path"]).read_text(encoding="utf-8"))
        uploaded = []
        def upload(path):
            uploaded.append(Path(path).read_bytes())
            if len(uploaded) == 1:
                Image.new("RGB", (20, 20), "green").save(second)
            return "https://mmbiz.qpic.cn/" + str(len(uploaded))
        self.client.upload_body_image.side_effect = upload
        result = pipeline.draft(**args, confirmed=pv["fingerprint"], client=self.client)
        self.assertTrue(result["checks"]["text_match"])
        self.assertEqual(uploaded[1], original)
        self.assertNotEqual(second.read_bytes(), original)
        self.assertEqual(Path(self.client.upload_cover.call_args.args[0]).read_bytes(), original)

    def test_changes_to_image_account_or_update_target_invalidate_confirmation(self):
        args = {**self.args, "account": self.account}
        old = pipeline.preview(**args)["fingerprint"]
        for alternate in ({"account": "other"}, {"media_id": "another-draft"}, {"quality": "high"}):
            changed = {**args, **alternate}
            self.assertNotEqual(old, pipeline.preview(**changed)["fingerprint"])
            with self.assertRaises(pipeline.PipelineError):
                pipeline.draft(**changed, confirmed=old, client=self.client)
        Image.new("RGB", (20, 20), "blue").save(self.image)
        current = pipeline.preview(**args)["fingerprint"]
        self.assertNotEqual(current, old)
        with self.assertRaises(pipeline.PipelineError):
            pipeline.draft(**args, confirmed=old, client=self.client)
        self.client.appid = "wrong-account"
        with self.assertRaises(pipeline.PipelineError):
            pipeline.draft(**args, confirmed=current, client=self.client)
        self.client.upload_body_image.assert_not_called()

    def test_legacy_preview_requires_rebinding_before_upload(self):
        with self.assertRaises(pipeline.PipelineError):
            pipeline.draft(**self.args, client=self.client)
        unbound = pipeline.preview(**self.args)
        for params in ({}, {"account": self.account}, {"confirmed": unbound["fingerprint"]},
                       {"account": self.account, "confirmed": unbound["fingerprint"]}):
            with self.subTest(params=params), self.assertRaises(pipeline.PipelineError):
                pipeline.draft(**self.args, client=self.client, **params)
        self.client.upload_body_image.assert_not_called()
        version = pipeline.preview(**self.args, account=self.account)["fingerprint"]
        result = pipeline.draft(**self.args, client=self.client, account=self.account, confirmed=version)
        self.assertTrue(result["checks"]["title_match"])
        self.assertEqual(result["media_id"], "draft")

    def test_external_prompts_keep_paths_family_and_private_terms_local(self):
        profile = {"identity": {"name": "姓名乙", "city": "城市甲", "bio": "个人简介"},
                   "family": {"members": [{"nickname": "家庭昵称", "age": 9}]},
                   "taboo": {"private": ["秘密地址"]}, "voice": {"habits": ["私人习惯"]}}
        reply = json.dumps({"blocks": [{"type": "image", "src": "image-1"}]})
        with mock.patch.object(pipeline.llm, "complete", return_value=reply) as complete:
            generated = pipeline.llm._expand_llm("周末。", [str(self.image)], profile, "daily")
        prompt = json.dumps(complete.call_args.args[0], ensure_ascii=False) + complete.call_args.kwargs["system"]
        self.assertEqual(generated["blocks"][0]["src"], str(self.image))
        self.assertIn("image-1", prompt)
        short = json.dumps(pipeline.rewrite_mod.build_input(profile, "周末。", [], "", ""), ensure_ascii=False)
        for term in (self.image.name, "姓名乙", "城市甲", "个人简介", "家庭昵称", "秘密地址", "私人习惯"):
            self.assertNotIn(term, prompt + short)
        with mock.patch.object(pipeline.llm, "available", return_value=True), \
             mock.patch.object(pipeline.llm, "complete") as complete:
            args = {**self.args, "rewrite": True, "text": "我到了秘密地址。", "profile": profile}
            with self.assertRaises(pipeline.PipelineError) as failure:
                pipeline.preview(**args)
            self.assertNotIn("秘密地址", str(failure.exception))
            complete.assert_not_called()

    def test_strict_cover_cannot_be_reencoded_behind_the_authors_back(self):
        args = {**self.args, "account": self.account, "quality": "lossless"}
        version = pipeline.preview(**args)["fingerprint"]
        with mock.patch.object(pipeline.images_mod, "COVER_LIMIT", 1), \
             mock.patch.object(pipeline.images_mod, "prepare", wraps=pipeline.images_mod.prepare) as prepare:
            with self.assertRaises(pipeline.PipelineError):
                pipeline.draft(**args, client=self.client, confirmed=version)
            self.assertEqual(prepare.call_args.args[1], "lossless")
        self.client.upload_body_image.assert_not_called()
        self.client.upload_cover.assert_not_called()

    def test_remote_match_never_overwrites_changed_local_pixels_or_unknown_cover(self):
        args = {**self.args, "account": self.account, "quality": "small"}
        version = pipeline.preview(**args)["fingerprint"]
        with mock.patch.object(pipeline.images_mod, "verify_remote", return_value={
                "cdn_px": "20x20", "cdn_bytes": 123, "lossless": True, "reason": ""}):
            result = pipeline.draft(**args, client=self.client, confirmed=version)
        body = result["quality"][0]
        self.assertFalse(body["lossless"])
        self.assertFalse(body["local_pixel_equal"])
        self.assertTrue(body["remote_pixel_equal"])
        self.assertIsNone(result["cover_quality"]["remote_pixel_equal"])

    def test_text_article_with_a_separate_cover(self):
        args = {**self.args, "image_paths": [], "cover": str(self.image), "account": self.account}
        version = pipeline.preview(**args)["fingerprint"]
        result = pipeline.draft(**args, client=self.client, confirmed=version)
        self.assertTrue(result["checks"]["text_match"])
        self.client.upload_body_image.assert_not_called()
        self.client.upload_cover.assert_called_once()

    def test_revised_quality_requires_an_explicit_target_and_retries_only_read(self):
        args = {**self.args, "account": self.account}
        first = pipeline.preview(**args)
        pipeline.draft(**args, client=self.client, confirmed=first["fingerprint"])
        args["quality"] = "high"
        pending = pipeline.preview(**args)
        with self.assertRaises(pipeline.PipelineError):
            pipeline.draft(**args, client=self.client, confirmed=pending["fingerprint"])
        self.client.update_draft.assert_not_called()
        self.client.upload_body_image.assert_called_once()
        args["media_id"] = "draft"
        version = pipeline.preview(**args)["fingerprint"]
        for _ in range(2):
            result = pipeline.draft(**args, client=self.client, confirmed=version)
            self.assertEqual(result["media_id"], "draft")
        self.client.update_draft.assert_called_once()
        self.assertTrue(result["reused"])
        self.assertEqual(self.client.upload_body_image.call_count, 2)

    def test_truncated_generation_preserves_fallback_in_preview_and_voice(self):
        fallback = pipeline.llm.expand(self.args["text"], [])
        fallback["truncated"] = True
        diagnose = pipeline.voice.diagnose

        def low_score(*args):
            return {**diagnose(*args), "recommend": "rewrite"}

        with mock.patch.object(pipeline.llm, "expand", return_value=fallback), \
             mock.patch.object(pipeline.voice, "diagnose", side_effect=low_score), \
             mock.patch.object(pipeline.llm, "available", return_value=True), \
             mock.patch.object(pipeline.rewrite_mod, "run") as revise:
            pv = pipeline.preview(**{**self.args, "rewrite": True})
            self.assertIn(self.args["text"], pv["content_html"])
            with contextlib.redirect_stdout(io.StringIO()):
                wx_publish.main(["voice", "--text", self.args["text"], "--rewrite"])
            revise.assert_not_called()

    def test_legacy_accountless_ledger_recovers_same_accounts_draft(self):
        args = {**self.args, "account": self.account}
        pv = pipeline.preview(**args)
        short_hash = hashlib.md5(self.image.read_bytes()).hexdigest()[:8]
        legacy_key = pipeline.state.fingerprint(pv["title"], pv["content_html"], [short_hash])
        pipeline.state.record(self.workdir, legacy_key, "old-id")
        self.client.get_draft.side_effect = lambda mid: {"news_item": [
            self.client.update_draft.call_args.args[1] if self.client.update_draft.called else
            {"title": pv["title"], "content": pv["content_html"]}
        ]}
        result = pipeline.draft(**args, confirmed=pv["fingerprint"], client=self.client)
        self.assertEqual(result["media_id"], "old-id")
        self.assertEqual(result["status"], "legacy_candidate")
        self.assertFalse(result["ok"])
        self.assertFalse(result["written"])
        self.assertTrue(result["reused"])
        self.client.update_draft.assert_not_called()
        self.client.upload_body_image.assert_not_called()
        self.client.add_draft.assert_not_called()

    def test_failed_full_generation_does_not_submit_its_fallback_for_rewriting(self):
        text = "我们要把抓手和闭环讲清楚。"
        response = mock.Mock(status_code=503, text="fixture unavailable")
        with mock.patch.dict("os.environ", {"LLM_API_KEY": "fixture"}), \
             mock.patch.object(pipeline.llm.requests, "post", return_value=response) as post:
            for cmd in ["voice", "preview"]:
                with self.subTest(cmd=cmd), contextlib.redirect_stdout(io.StringIO()) as output:
                    code = wx_publish.main([cmd, "--rewrite", "--text", text, "--workdir", str(self.workdir)])
                    result = json.loads(output.getvalue())
                    self.assertEqual(code, 0)
                    self.assertIn("503", " ".join(result["warnings"]))
                    self.assertFalse(result.get("rewrite"))
                    post.assert_called_once()
                    post.reset_mock()

    def test_refresh_replays_the_full_body_and_cover_upload(self):
        import requests

        source = self.image.read_bytes()
        client = pipeline.wx.WxClient("fixture", "fixture", self.workdir / "cache")
        for upload in [client.upload_body_image, client.upload_cover]:
            bodies = []

            def respond(url, **kwargs):
                body = requests.Request("POST", url, files=kwargs["files"]).prepare().body
                bodies.append(body)
                data = {"errcode": 40001} if len(bodies) == 1 else {"url": "body", "media_id": "cover"}
                return mock.Mock(json=lambda: data)

            with self.subTest(upload=upload.__name__), mock.patch.object(client, "token", return_value="fixture"), \
                 mock.patch.object(pipeline.wx.requests, "post", side_effect=respond):
                upload(self.image)
                self.assertEqual(len(bodies), 2)
                self.assertTrue(all(source in body for body in bodies))

    def test_readback_checks_title_body_and_image_order_despite_style_changes(self):
        article = {"title": "原题", "thumb_media_id": "cover",
                   "content": '<section>甲<span>乙</span><img src="a"><img src="b"></section>'}

        def read(title, body, cover="cover"):
            self.client.get_draft.side_effect = None
            self.client.get_draft.return_value = {
                "news_item": [{"title": title, "content": body, "thumb_media_id": cover}]
            }
            return pipeline._verify_draft(self.client, "id", article)

        correct = read("原题", '<section style="color:red">甲乙<img data-src="a"><img src="b"></section>')
        self.assertTrue(correct["title_match"] and correct["text_match"] and correct["all_images_in_content"])
        self.assertTrue(correct["cover_match"] and correct["content_order_match"])
        wrong = read("另一个标题", '<section>甲<img src="b"><img src="a"></section>')
        self.assertFalse(wrong["title_match"])
        self.assertFalse(wrong["text_match"])
        self.assertFalse(wrong["all_images_in_content"])
        moved = read("原题", '<section>甲<img src="a">乙<img src="b"></section>', cover="other-cover")
        self.assertTrue(moved["text_match"] and moved["all_images_in_content"])
        self.assertFalse(moved["content_order_match"])
        self.assertFalse(moved["cover_match"])

    def test_readback_timeout_returns_created_media_id_and_readback_exit_code(self):
        from requests.exceptions import Timeout

        args = ["--text", self.args["text"], "--images", str(self.image), "--scene", "daily",
                "--workdir", str(self.workdir), "--account", self.account]
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(wx_publish.main(["preview", *args]), 0)
        version = json.loads(output.getvalue())["fingerprint"]
        self.client.get_draft.side_effect = Timeout("access_token=private-token")
        with mock.patch.object(pipeline.wx, "from_env", return_value=self.client), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            code = wx_publish.main(["draft", *args, "--confirmed", version])
        result = json.loads(output.getvalue())
        self.assertEqual(code, wx_publish.EXIT["readback"])
        self.assertFalse(result["ok"])
        self.assertFalse(result["checks"]["readback"])
        self.assertEqual(result["media_id"], "draft")
        self.assertNotIn("private-token", output.getvalue())
        self.client.add_draft.assert_called_once()


class ImageEvidenceTests(unittest.TestCase):
    def test_pixel_evidence_includes_alpha_and_does_not_infer_from_size(self):
        def png(color, compression=0):
            data = io.BytesIO()
            Image.new("RGBA", (20, 20), color).save(data, "PNG", compress_level=compression)
            return data.getvalue()
        original = png((255, 0, 0, 128))
        for data, expected in ((png((0, 0, 255, 128)), False), (png((255, 0, 0, 127)), False),
                               (png((255, 0, 0, 128), 9), True)):
            self.assertEqual(len(original) == len(data), not expected)
            with mock.patch("requests.get", return_value=mock.Mock(content=data)):
                no_reference = pipeline.images_mod.verify_remote("test", "20x20", len(original))
                self.assertIsNone(no_reference["lossless"])
                with Image.open(io.BytesIO(original)) as image:
                    digest = pipeline.images_mod.pixel_digest(image)
                verified = pipeline.images_mod.verify_remote("test", "20x20", len(original),
                                                             prepared_digest=digest)
                self.assertIs(verified["lossless"], expected)


if __name__ == "__main__":
    unittest.main()
