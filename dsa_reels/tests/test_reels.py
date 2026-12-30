import json
from pathlib import Path
from unittest.mock import Mock

from unittest import TestCase
assertions = TestCase()

from src.reels import ReelPublisher, publish_reel


def test_reel_upload_protocol(tmp_path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"video")
    session = Mock()
    session.request.return_value.ok = True
    session.request.return_value.json.return_value = {"id":"123","uri":"https://rupload.facebook.com/ig-api-upload/v25.0/123"}
    session.post.return_value.ok = True
    session.post.return_value.json.return_value = {"success":True}
    publisher = ReelPublisher("test-token","456",session)
    assert publisher.create_upload(video,"caption") == "123"
    assert session.request.call_args.kwargs["data"] == {"media_type":"REELS","upload_type":"resumable","caption":"caption"}
    assert session.post.call_args.kwargs["headers"]["file_size"] == "5"
    assert session.post.call_args.args[0].startswith("https://rupload.facebook.com/")
    session.request.return_value.json.return_value = {"id":"789"}
    assert publisher.publish("123") == "789"
    assert session.request.call_args.kwargs["data"] == {"creation_id":"123"}


def test_reel_rejects_untrusted_upload(tmp_path):
    session = Mock()
    session.request.return_value.ok = True
    session.request.return_value.json.return_value = {"id":"123","uri":"https://rupload.facebook.com.evil.test/ig-api-upload/v25.0/123"}
    with assertions.assertRaisesRegex(RuntimeError,"trusted"):
        ReelPublisher("test-token","456",session).create_upload(tmp_path/"video.mp4","caption")
    session.post.assert_not_called()


def test_publish_once_with_persistent_checkpoint(tmp_path):
    script = {"title":"Two Sum","caption":"Example","tags":["#dsa"]}
    history = tmp_path/"history.json"
    checkpoint_states = []
    def save(path, state):
        path.write_text(json.dumps(state))
        checkpoint_states.append(state["two sum"]["state"])
    publisher = Mock()
    publisher.create_upload.return_value = "123"
    publisher.wait.return_value = "FINISHED"
    publisher.publish.return_value = "789"
    assert publish_reel(tmp_path/"video.mp4",script,publisher,history,save,prepare=False) == "789"
    assert checkpoint_states == ["ready","publishing","published"]
    assert publish_reel(tmp_path/"video.mp4",script,publisher,history,save,prepare=False) == "789"
    publisher.publish.assert_called_once()


def test_uncertain_publish_never_resubmits(tmp_path):
    script = {"title":"Two Sum","caption":"Example","tags":["#dsa"]}
    history = tmp_path/"history.json"
    history.write_text(json.dumps({"two sum":{"state":"publishing","container_id":"123"}}))
    publisher = Mock()
    publisher.status.return_value = "FINISHED"
    with assertions.assertRaisesRegex(RuntimeError,"Uncertain"):
        publish_reel(tmp_path/"video.mp4",script,publisher,history,prepare=False)
    publisher.publish.assert_not_called()
    publisher.create_upload.assert_not_called()
    publisher.status.return_value = "PUBLISHED"
    publish_reel(tmp_path/"video.mp4",script,publisher,history,prepare=False)
    assert json.loads(history.read_text())["two sum"]["state"] == "published"
    publisher.publish.assert_not_called()
