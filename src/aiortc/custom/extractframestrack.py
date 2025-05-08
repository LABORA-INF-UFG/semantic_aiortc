import os
from av.video.frame import VideoFrame  # Import VideoFrame for type checking
from aiortc import MediaStreamTrack

class ExtractFramesTrack(MediaStreamTrack):
    """
    A MediaStreamTrack that saves video frames as PNG images.
    """

    def __init__(self, track: MediaStreamTrack, output_dir: str = "saved_frames"):
        super().__init__()  # Initialize the base class
        self.track = track  # The original track to process
        self.output_dir = os.path.expanduser(output_dir)
        os.makedirs(self.output_dir, exist_ok=True) 
        print(f"Extracting frames to directory: {output_dir}")
        self.frame_counter = 0 

    async def recv(self) -> VideoFrame:
        # Receive the next frame from the original track
        frame = await self.track.recv()

        # Save the frame as a PNG image
        if isinstance(frame, VideoFrame):
            try:
                filename = os.path.join(self.output_dir, f"frame_{self.frame_counter}.png")
                frame.to_image().save(filename)
                print(f"Saved frame as {filename}")
                self.frame_counter += 1
            except Exception as e:
                print(f"Failed to save frame: {e}")

        # Return the frame for further processing
        return frame