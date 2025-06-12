import os
import cv2
import numpy as np
from aiortc.codecs.vpx import Vp8Encoder
from PIL import Image
from av import VideoFrame

class CustomVp8Encoder(Vp8Encoder):
    ROLE = None
    SAVE_FRAMES = None
    FRAME_NUMBER = 0
    RESIZE_TO = (64, 64)  # (width, height)

    def resize_frame(self, frame):
        if not isinstance(frame, VideoFrame) or not self.RESIZE_TO:
            return frame

        # Convert to ndarray in BGR format for OpenCV
        img = frame.to_ndarray(format="bgr24")
        resized_img = cv2.resize(img, self.RESIZE_TO, interpolation=cv2.INTER_CUBIC)

        # Create new VideoFrame from resized ndarray
        new_frame = VideoFrame.from_ndarray(resized_img, format="bgr24")
        new_frame.pts = frame.pts
        new_frame.time_base = frame.time_base
        return new_frame

    def encode(self, frame, force_keyframe=False):
        # resize offer frames
        if(self.ROLE == "offer"):
            frame = self.resize_frame(frame)

        if self.SAVE_FRAMES:
            try:
                # Ensure the directory exists
                os.makedirs(self.SAVE_FRAMES, exist_ok=True)

                # Save the frame before encoding
                filename = f"{self.SAVE_FRAMES}/frame_{self.FRAME_NUMBER}.png"
                frame.to_image().save(filename)
                print(f"Saved frame as {filename}")
                self.FRAME_NUMBER += 1
            except Exception as e:
                print(f"Failed to save frame: {e}")

        # Proceed with encoding
        return super().encode(frame, force_keyframe)