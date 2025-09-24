import argparse
import asyncio
import logging
import math
import os

import cv2
import numpy
from aiortc import (
    RTCIceCandidate,
    RTCPeerConnection,
    RTCSessionDescription,
    VideoStreamTrack,
    RTCRtpSender,
)
from aiortc.contrib.media import MediaBlackhole, MediaPlayer, MediaRecorder
from aiortc.contrib.signaling import BYE, add_signaling_arguments, create_signaling
from aiortc.custom.extractframestrack import ExtractFramesTrack
from aiortc.custom.upscaleframestrack import UpscaleFramesTrack
from aiortc.custom.customvp8encoder import CustomVp8Encoder

from av import VideoFrame

from trafficcontrol import set_bandwidth_limit, set_network_delay, clear_traffic_control  # Import traffic control functions

logger = logging.getLogger(__name__)

class FlagVideoStreamTrack(VideoStreamTrack):
    """
    A video track that returns an animated flag.
    """

    def __init__(self):
        super().__init__()  # don't forget this!
        self.counter = 0
        height, width = 480, 640

        # generate flag
        data_bgr = numpy.hstack(
            [
                self._create_rectangle(
                    width=213, height=480, color=(255, 0, 0)
                ),  # blue
                self._create_rectangle(
                    width=214, height=480, color=(255, 255, 255)
                ),  # white
                self._create_rectangle(width=213, height=480, color=(0, 0, 255)),  # red
            ]
        )

        # shrink and center it
        M = numpy.float32([[0.5, 0, width / 4], [0, 0.5, height / 4]])
        data_bgr = cv2.warpAffine(data_bgr, M, (width, height))

        # compute animation
        omega = 2 * math.pi / height
        id_x = numpy.tile(numpy.array(range(width), dtype=numpy.float32), (height, 1))
        id_y = numpy.tile(
            numpy.array(range(height), dtype=numpy.float32), (width, 1)
        ).transpose()

        self.frames = []
        for k in range(30):
            phase = 2 * k * math.pi / 30
            map_x = id_x + 10 * numpy.cos(omega * id_x + phase)
            map_y = id_y + 10 * numpy.sin(omega * id_x + phase)
            self.frames.append(
                VideoFrame.from_ndarray(
                    cv2.remap(data_bgr, map_x, map_y, cv2.INTER_LINEAR), format="bgr24"
                )
            )

    async def recv(self):
        pts, time_base = await self.next_timestamp()

        frame = self.frames[self.counter % 30]
        frame.pts = pts
        frame.time_base = time_base
        self.counter += 1
        return frame

    def _create_rectangle(self, width, height, color):
        data_bgr = numpy.zeros((height, width, 3), numpy.uint8)
        data_bgr[:, :] = color
        return data_bgr


async def run(pc, player, recorder, signaling, role):
    def force_codec(pc, sender, forced_codec):
        if forced_codec is None:
            return
        logger.info("Forcing codec '%s'", forced_codec)
        kind = forced_codec.split("/")[0]
        codecs = RTCRtpSender.getCapabilities(kind).codecs
        logger.debug("Available codecs for %s: %s", kind, [codec.mimeType for codec in codecs])
        transceiver = next(t for t in pc.getTransceivers() if t.sender == sender)
        transceiver.setCodecPreferences(
            [codec for codec in codecs if codec.mimeType == forced_codec]
        )

    def add_tracks():
        if player and player.audio:
            audio_sender = pc.addTrack(player.audio)
            force_codec(pc, audio_sender, args.audio_codec)

        if player and player.video:
            video_sender = pc.addTrack(player.video)
            force_codec(pc, video_sender, args.video_codec)
        else:
            video_sender = pc.addTrack(FlagVideoStreamTrack())
            force_codec(pc, video_sender, args.video_codec)

    @pc.on("track")
    def on_track(track):
        print("Receiving %s" % track.kind)

        # Handle video tracks and extract frames if role is "answer"
        if track.kind == "video":
            # Check role
            if role == "offer":
                CustomVp8Encoder.SAVE_FRAME_SIZE = True
                if args.extract_frames:
                    CustomVp8Encoder.SAVE_FRAMES = args.extract_frames
            elif role == "answer":
                if args.no_upscale:
                    if args.extract_frames:
                        # Add ExtractFrames track
                        ef_track = ExtractFramesTrack(track, output_dir=args.extract_frames)
                        recorder.addTrack(ef_track)
                else:
                    # Add Upscaler track
                    up_track = UpscaleFramesTrack(track, args.extract_frames, args.model)
                    recorder.addTrack(up_track)
        else:
            # Add audio tracks directly to the recorder
            recorder.addTrack(track)

    # Apply traffic control rules (not tested yet)
    if args.interface:
        if args.bandwidth:
            set_bandwidth_limit(args.interface, args.bandwidth)
        if args.delay:
            set_network_delay(args.interface, args.delay)

    # connect signaling
    await signaling.connect()

    if role == "offer":
        # send offer
        add_tracks()
        await pc.setLocalDescription(await pc.createOffer())
        logger.debug("Local SDP after forcing codec:\n%s", pc.localDescription.sdp)  # Log local SDP
        await signaling.send(pc.localDescription)

    # consume signaling
    try:
        while True:
            obj = await signaling.receive()

            if isinstance(obj, RTCSessionDescription):
                await pc.setRemoteDescription(obj)
                logger.debug("Remote SDP:\n%s", pc.remoteDescription.sdp)  # Log remote SDP
                await recorder.start()

                if obj.type == "offer":
                    # send answer
                    add_tracks()
                    await pc.setLocalDescription(await pc.createAnswer())
                    await signaling.send(pc.localDescription)
            elif isinstance(obj, RTCIceCandidate):
                await pc.addIceCandidate(obj)
            elif obj is BYE:
                print("Exiting")
                break
    finally:
        # Clear traffic control rules
        if args.interface:
            clear_traffic_control(args.interface)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Video stream from the command line")
    parser.add_argument("role", choices=["offer", "answer"])
    parser.add_argument("--play-from", help="Read the media from a file and sent it.")
    parser.add_argument("--record-to", help="Write received media to a file.")
    parser.add_argument("--verbose", "-v", action="count")
    # Add specific codec arguments
    parser.add_argument(
        "--audio-codec", help="Force a specific audio codec (e.g. audio/opus)"
    )
    parser.add_argument(
        "--video-codec", help="Force a specific video codec (e.g. video/H264)"
    )
    parser.add_argument(
        "--extract-frames", help="Extract received frames to the specified directory"
    )
    parser.add_argument(
        "--resize-to", help="Resize input video to width, height (e.g., 64x64)"
    )
    parser.add_argument(
        "--interface", help="Network interface to apply traffic control rules"
    )
    parser.add_argument(
        "--bandwidth", help="Set bandwidth limit (e.g., 1mbit, 500kbit)"
    )
    parser.add_argument(
        "--delay", help="Set network delay (e.g., 100ms, 200ms)"
    )
    parser.add_argument(
        "--no-upscale", help="Disable frame upscaling", action="store_true"
    )
    parser.add_argument(
        "--model", help="Model to use for upscaling (e.g., 64-256, 256-1024)"
    )
    add_signaling_arguments(parser)
    args = parser.parse_args()

    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)

    # create signaling and peer connection
    signaling = create_signaling(args)
    pc = RTCPeerConnection()

    # create media source
    if args.play_from:
        player = MediaPlayer(args.play_from)
    else:
        player = None

    # create media sink
    if args.record_to:
        recorder = MediaRecorder(args.record_to)
    else:
        recorder = MediaBlackhole()

    if args.resize_to:
        try:
            width, height = map(int, args.resize_to.lower().split('x'))
            CustomVp8Encoder.RESIZE_TO = (width, height)
        except Exception as e:
            raise ValueError(f"Invalid format for --resize-to (expected WIDTHxHEIGHT): {args.resize_to}") from e

    # run event loop
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(
            run(
                pc=pc,
                player=player,
                recorder=recorder,
                signaling=signaling,
                role=args.role,
            )
        )
    except KeyboardInterrupt:
        pass
    finally:
        # cleanup
        loop.run_until_complete(recorder.stop())
        loop.run_until_complete(signaling.close())
        loop.run_until_complete(pc.close())
