.. image:: docs/_static/aiortc.svg
   :width: 120px
   :alt: aiortc

.. image:: https://img.shields.io/pypi/l/aiortc.svg
   :target: https://pypi.python.org/pypi/aiortc
   :alt: License

.. image:: https://img.shields.io/pypi/v/aiortc.svg
   :target: https://pypi.python.org/pypi/aiortc
   :alt: Version

.. image:: https://img.shields.io/pypi/pyversions/aiortc.svg
   :target: https://pypi.python.org/pypi/aiortc
   :alt: Python versions

.. image:: https://github.com/aiortc/aiortc/workflows/tests/badge.svg
   :target: https://github.com/aiortc/aiortc/actions
   :alt: Tests

.. image:: https://img.shields.io/codecov/c/github/aiortc/aiortc.svg
   :target: https://codecov.io/gh/aiortc/aiortc
   :alt: Coverage

.. image:: https://readthedocs.org/projects/aiortc/badge/?version=latest
   :target: https://aiortc.readthedocs.io/
   :alt: Documentation

What is ``aiortc``?
-------------------

``aiortc`` is a library for `Web Real-Time Communication (WebRTC)`_ and
`Object Real-Time Communication (ORTC)`_ in Python. It is built on top of
``asyncio``, Python's standard asynchronous I/O framework.

The API closely follows its Javascript counterpart while using pythonic
constructs:

- promises are replaced by coroutines
- events are emitted using ``pyee.EventEmitter``

To learn more about ``aiortc`` please `read the documentation`_.

.. _Web Real-Time Communication (WebRTC): https://webrtc.org/
.. _Object Real-Time Communication (ORTC): https://ortc.org/
.. _read the documentation: https://aiortc.readthedocs.io/en/latest/

Why should I use ``aiortc``?
----------------------------

The main WebRTC and ORTC implementations are either built into web browsers,
or come in the form of native code. While they are extensively battle tested,
their internals are complex and they do not provide Python bindings.
Furthermore they are tightly coupled to a media stack, making it hard to plug
in audio or video processing algorithms.

In contrast, the ``aiortc`` implementation is fairly simple and readable. As
such it is a good starting point for programmers wishing to understand how
WebRTC works or tinker with its internals. It is also easy to create innovative
products by leveraging the extensive modules available in the Python ecosystem.
For instance you can build a full server handling both signaling and data
channels or apply computer vision algorithms to video frames using OpenCV.

Furthermore, a lot of effort has gone into writing an extensive test suite for
the ``aiortc`` code to ensure best-in-class code quality.

Implementation status
---------------------

``aiortc`` allows you to exchange audio, video and data channels and
interoperability is regularly tested against both Chrome and Firefox. Here are
some of its features:

- SDP generation / parsing
- Interactive Connectivity Establishment, with half-trickle and mDNS support
- DTLS key and certificate generation
- DTLS handshake, encryption / decryption (for SCTP)
- SRTP keying, encryption and decryption for RTP and RTCP
- Pure Python SCTP implementation
- Data Channels
- Sending and receiving audio (Opus / PCMU / PCMA)
- Sending and receiving video (VP8 / H.264)
- Bundling audio / video / data channels
- RTCP reports, including NACK / PLI to recover from packet loss

Installing
----------

The easiest way to install ``aiortc`` is to run:

.. code:: bash

    pip install aiortc

Building from source
--------------------

To build from source you will need to install a couple of libraries. In this guide used ``Ubuntu 24.04`` and ``Python 3.12.3``. Anaconda was used to manage the python environment.

Install OS dependencies:

.. code:: bash

    apt-get install -y libavdevice-dev libavfilter-dev libopus-dev libvpx-dev pkg-config libsrtp2-dev ffmpeg


Install Anaconda:

- Get the lastest installation file at `Anaconda Distribution page`_.

- Install the ``.sh`` file:
.. code:: bash

    bash Anaconda3-2024.10-1-Linux-x86_64.sh

Create and activate conda environment:

.. code:: bash

    conda create -n aiortc python=3.12.3
    conda activate aiortc

Clone and install aiortc from source:

.. code:: bash

    git clone https://github.com/LABORA-INF-UFG/semantic_aiortc.git
    cd semantic_aiortc/
    python3 setup.py install

Install remaining packages:

.. code:: bash

    python3 -m pip install opencv-python==4.11.0.86 pillow==11.1.0 yt-dlp==2025.3.31

.. _Anaconda Distribution page: https://www.anaconda.com/products/distribution

Test installation
~~~~~~~~~~~~~~~~~
Run ``videostream-cli`` example to validate aiortc installation.

Get a sample video to use as input:

.. code:: bash

    yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]" "https://youtu.be/krDWc30PAGg" -o "input.mp4"

Run the ``offer`` with the downloaded video as input:

.. code:: bash

    python3 cli.py offer --signaling-path /tmp/test.sock --signaling unix-socket --play-from input.mp4

On a different terminal instance, run the ``answer`` with the output video name:

.. code:: bash

    python3 cli.py answer --signaling-path /tmp/test.sock --signaling unix-socket --record-to output.mp4

It is possible to select specific codecs to stream. Check the options with ``python3 cli.py --help``.

License
-------

``aiortc`` is released under the `BSD license`_.

.. _BSD license: https://aiortc.readthedocs.io/en/latest/license.html
