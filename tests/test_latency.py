from __future__ import annotations

from voice_agent.cli import main
from voice_agent.latency import TurnLatency, latency_stats
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_latency_pairs_latest_user_stop_with_next_bot_start():
    latency = TurnLatency()
    assert latency.bot_started(0) is None
    latency.user_stopped(1_000_000_000)
    latency.user_stopped(2_000_000_000)
    assert latency.bot_started(2_250_000_000) == 0.25
    assert latency.bot_started(3_000_000_000) is None
    latency.user_stopped(4_000_000_000)
    assert latency.bot_started(4_000_000_000) == 0


def test_latency_stats():
    assert latency_stats([]) is None
    assert latency_stats([0.25]) == (1, 0.25, 0.25)
    assert latency_stats(list(reversed(range(1, 11)))) == (10, 5.5, 9)


def test_latency_cli_reads_glob_and_deduplicates_paths(tmp_path, capsys):
    first = TranscriptLogger("first", tmp_path)
    second = TranscriptLogger("second", tmp_path)
    first.write("user", "Xin chào")
    first.write_latency(0.25)
    second.write_latency(0.75)

    row = read_transcript(first.path)[1]
    assert row["type"] == "latency"
    assert row["latency_s"] == 0.25
    assert row["session"] == "first"
    assert "ts" in row
    assert main(["latency", str(first.path), str(tmp_path / "transcript-*.jsonl")]) == 0
    assert capsys.readouterr().out == "count=2 mean=0.500 s p90=0.750 s\n"


def test_latency_cli_handles_no_data(tmp_path, capsys):
    log = TranscriptLogger("old", tmp_path)
    log.write("user", "Xin chào")

    for path in (log.path, tmp_path / "missing-*.jsonl"):
        assert main(["latency", str(path)]) == 0
        assert "count=0" in capsys.readouterr().out


async def test_latency_observer_uses_frame_clock_and_ignores_broadcast_siblings(tmp_path):
    from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

    from voice_agent.bot import LatencyObserver

    log = TranscriptLogger("observer", tmp_path)
    observer = LatencyObserver(log)
    assert not observer.observe_every_push
    source, destination = FrameProcessor(), FrameProcessor()
    stop = UserStoppedSpeakingFrame()
    sibling = UserStoppedSpeakingFrame()
    stop.broadcast_sibling_id = sibling.id
    sibling.broadcast_sibling_id = stop.id

    for frame, direction, timestamp in (
        (BotStartedSpeakingFrame(), FrameDirection.DOWNSTREAM, 0),
        (stop, FrameDirection.DOWNSTREAM, 1_000_000_000),
        (sibling, FrameDirection.UPSTREAM, 1_050_000_000),
        (BotStartedSpeakingFrame(), FrameDirection.DOWNSTREAM, 1_250_000_000),
        (BotStartedSpeakingFrame(), FrameDirection.DOWNSTREAM, 2_000_000_000),
    ):
        await observer.on_push_frame(FramePushed(source, destination, frame, direction, timestamp))

    assert [row["latency_s"] for row in read_transcript(log.path)] == [0.25]
