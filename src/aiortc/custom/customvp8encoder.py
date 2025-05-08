import os
from aiortc.codecs.vpx import Vp8Encoder

class CustomVp8Encoder(Vp8Encoder):
    SAVE_FRAMES = None
    FRAME_NUMBER = 0

    def encode(self, frame, force_keyframe=False):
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