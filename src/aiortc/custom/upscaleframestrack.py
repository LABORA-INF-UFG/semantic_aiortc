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

    def __init__(self, track: MediaStreamTrack, output_dir: str = "upscaled_frames"):
        super().__init__()
        self.track = track
        self.output_dir = os.path.expanduser(output_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        print(f"Extracting and upscaling frames to directory: {output_dir}")
        self.frame_counter = 0
        # Init SRGAN model
        self.srgan = SRGAN()
        self.srgan.generator.load_weights("/home/elton/Repositories/aiortc/src/aiortc/custom/models/srgan/saved_model/generator_final_64x64.weights.h5")

    async def recv(self) -> VideoFrame:
        # Receive the next frame from the original track
        frame = await self.track.recv()

        if isinstance(frame, VideoFrame):
            try:
                start_total = time.time()

                # Convert VideoFrame to numpy array (PIL Image)
                img = frame.to_image().convert('RGB')
                img_np = np.array(img).astype(np.float32) / 127.5 - 1.0  # [-1, 1]
                img_np = np.expand_dims(img_np, axis=0)

                # Time the upscaling
                start_upscale = time.time()
                gen = self.srgan.generator.predict(img_np)
                end_upscale = time.time()

                gen = 0.5 * gen + 0.5
                gen_img = (gen[0] * 255).astype(np.uint8)

                # Convert back to VideoFrame for further processing
                upscaled_frame = VideoFrame.from_ndarray(gen_img, format="rgb24")
                upscaled_frame.pts = frame.pts
                upscaled_frame.time_base = frame.time_base
                frame = upscaled_frame

                # Save or process upscaled image as needed
                gen_pil = Image.fromarray(gen_img)
                filename = os.path.join(self.output_dir, f"upscaled_{self.frame_counter}.png")
                gen_pil.save(filename)

                end_total = time.time()
                print(f"Upscaling took {end_upscale - start_upscale:.3f} seconds, total recv took {end_total - start_total:.3f} seconds")

                self.frame_counter += 1

            except Exception as e:
                print(f"Failed to upscale frame: {e}")

        # If not a VideoFrame or error, return the original frame
        return frame