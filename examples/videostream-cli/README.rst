Video channel CLI
=================

This example illustrates the establishment of a video stream using an
RTCPeerConnection and demonstrates how to customize the transmission pipeline
using aiortc. In this project, we extended the basic pipeline to support
advanced features such as frame upscaling (using SRGAN) and frame extraction
to disk, allowing for flexible experimentation with real-time video processing.

You can choose to enable or disable upscaling, and to extract frames to disk or not,
on both the sender (offer) and receiver (answer) sides. This makes it easy to test
different processing scenarios, compare results, and debug your media pipeline.

This example also illustrates how to use a MediaRecorder to capture media to a
file and how to use custom tracks to handle encoding and decoding media.

Make sure that you have followed the installation instructions in the
`README <../../README.rst>`_ file.:

Download sample video:
-------------------
Get a sample video to use as input:

.. code:: bash

    yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]" "https://youtu.be/annk7l_V0nY" -o "input.mp4"


Running the example
-------------------

To run the example, you will need a instance of the `cli offer` and `cli answer`. 
We are using a signaling server based on Unix sockets for this example, so every instance 
of `cli offer` and `cli answer` must connect to the same socket:

.. code-block:: console

   $ python3 cli.py offer --signaling unix-socket --signaling-path /tmp/test.sock
   $ python3 cli.py answer --signaling unix-socket --signaling-path /tmp/test.sock

Each instance has its own parameters and can be combined as needed:

- **With upscaling:** The received video is upscaled using SRGAN before being recorded or frames are extracted.
- **Without upscaling:** The received video is processed as-is.
- **With frame extraction:** Each received (or upscaled) frame is saved as a PNG image in the specified directory.
- **Without frame extraction:** No frames are saved as images; only the video file is recorded (if `--record-to` is used).

Below are example commands for each role.

Offer (Sender)
--------------

You can send video from a file or use the default animated flag. You may also extract the sent frames.

**Send video from file, resize, and extract frames:**

.. code-block:: console

   $ python3 cli.py offer --play-from input.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --resize-to 64x64 --extract-frames sent_frames

- `--play-from input.mp4`: Use a video file as the source.
- `--resize-to 64x64`: Resize the video before sending.
- `--extract-frames sent_frames`: Save each sent frame as a PNG in `sent_frames/`.

**Send video without extracting frames:**

.. code-block:: console

   $ python3 cli.py offer --play-from input.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --resize-to 64x64

Answer (Receiver)
-----------------

You can record the received video, extract frames, and choose whether to apply upscaling.

**Record upscaled video and extract upscaled frames:**

.. code-block:: console

   $ python3 cli.py answer --record-to output.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --extract-frames upscaled_frames

- `--record-to output.mp4`: Save the received (upscaled) video to a file.
- `--extract-frames upscaled_frames`: Save each upscaled frame as a PNG in `upscaled_frames/`.

**Record received video and extract frames without upscaling:**

.. code-block:: console

   $ python3 cli.py answer --record-to output.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --extract-frames received_frames --no-upscale

- `--no-upscale`: Disables upscaling; frames are saved and recorded as received.

**Record received video only (no upscaling, no frame extraction):**

.. code-block:: console

   $ python3 cli.py answer --record-to output.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --no-upscale

**Extract frames only, without recording video:**

.. code-block:: console

   $ python3 cli.py answer --extract-frames received_frames --no-upscale --signaling unix-socket --signaling-path /tmp/test.sock

Options Summary
---------------

- `--no-upscale`: Disable frame upscaling (default is to upscale on the answer side).
- `--extract-frames DIR`: Save each frame as a PNG in the specified directory.
- `--resize-to WxH`: Resize video before sending (offer side).
- `--record-to FILE`: Record the received video to a file (answer side).

Check all available options with:

.. code-block:: console

   $ python3 cli.py --help


Typical Usage:
------------------
This section shows the typical commands used for experiments with this CLI. 

- The sender (offer) command streams a video file, resizes it to match SR-GAN requirements, 
and saves each sent frame as a PNG image. 
- The receiver (answer) command records the received (upscaled) video to a file and also 
saves each upscaled frame as a PNG image. 

These commands demonstrate a full pipeline with both frame extraction and upscaling enabled.

At sender side:

.. code-block:: console

   $ python3 cli.py offer --play-from input.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --resize-to 64x64 --extract-frames sent_frames

At receiver side:

.. code-block:: console

   $ python3 cli.py answer --record-to output.mp4 --signaling unix-socket --signaling-path /tmp/test.sock --extract-frames upscaled_frames