import os
from av.video.frame import VideoFrame
from aiortc import MediaStreamTrack
from PIL import Image

# Import the SRGAN model
from aiortc.custom.models.srgan.srgan import SRGAN

import numpy as np
import time

class UpscaleFramesTrack(MediaStreamTrack):
    """
    A MediaStreamTrack that inputs video frames to SRGAN model, upscales them, and saves the upscaled images.
    """

    def __init__(self, track: MediaStreamTrack, output_dir: str = "generated"):
        super().__init__()
        self.track = track
        self.output_dir = None
        if output_dir:
            self.output_dir = os.path.expanduser(output_dir)
            os.makedirs(self.output_dir, exist_ok=True)
            print(f"Saving upscaled frames to directory: {output_dir}")
        # Init SRGAN model
        self.srgan = SRGAN()
        self.srgan.generator.load_weights("/home/elton/Repositories/aiortc/src/aiortc/custom/models/srgan/saved_model/generator_final_64_to_256.weights.h5")
        # Warm up the model with a dummy input
        dummy_input = np.zeros((1, 64, 64, 3), dtype=np.float32)  # Adjust shape to your model's input
        _ = self.srgan.generator.predict(dummy_input)
        # Buff vars
        self.buff_time = 0 # Time needed to SRGAN starts
        self.buffered_frame = None

    async def recv(self) -> VideoFrame:
        # Receive the next frame from the original track
        frame = await self.track.recv()

        if isinstance(frame, VideoFrame):
            start_time = time.time()

            frame = self.upscale_frame(frame)
            self.save_frame(frame)

            uptime = time.time() - start_time
            print(f"Total recv took {uptime:.3f} seconds")
            # buff vars
            self.buff_time += uptime - 0.033 # Assuming 30 FPS, adjust as needed

        return frame

    
    def upscale_frame(self, frame: VideoFrame):
        """
        Upscale a single frame using the SRGAN model.
        """
        # Skip upscaling
        if not frame.key_frame and self.buff_time > 1:
            # self.buffered_frame.pts = frame.pts
            # return self.buffered_frame
            return frame
        try:
            # Convert VideoFrame to numpy array (PIL Image)
            img = frame.to_image().convert('RGB')
            img_np = np.array(img).astype(np.float32) / 127.5 - 1.0  # [-1, 1]
            img_np = np.expand_dims(img_np, axis=0)

            gen = self.srgan.generator.predict(img_np)
            gen = 0.5 * gen + 0.5
            gen_img = (gen[0] * 255).astype(np.uint8)

            # Convert back to VideoFrame for further processing
            upscaled_frame = VideoFrame.from_ndarray(gen_img, format="rgb24")
            upscaled_frame.pts = frame.pts
            upscaled_frame.time_base = frame.time_base
            frame = upscaled_frame
            # updated buffered frame
            # self.buffered_frame = frame
        except Exception as e:
            print(f"Failed to upscale frame: {e}")
        return frame

    def save_frame(self, frame: VideoFrame):
            """
            Save a single frame as a PNG image.
            """
            if not self.output_dir:
                return
            # Format frame.time with 2 decimals and replace '.' with '_'
            time_str = f"{frame.time:.2f}".replace('.', '_') if frame.time is not None else "none"
            filename = os.path.join(self.output_dir, f"{time_str}-{frame.pts}.png")
            frame.to_image().save(filename)
            # print(f"Saved frame as {filename} | {frame.pts} | {frame.time}")
