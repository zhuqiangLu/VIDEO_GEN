
from openai import OpenAI
import asyncio



class VideoGenerator:
    def __init__(self, api_key):
        self.openai = OpenAI(api_key=api_key)

    def request_video_generation(self, prompt, dst):
        video = self.openai.videos.create(
            model="sora-2",
            prompt=prompt,
        )
        


        print("Video generation started:", video)

        progress = getattr(video, "progress", 0)
        bar_length = 30

        while video.status in ("in_progress", "queued"):
            # Refresh status
            video = openai.videos.retrieve(video.id)
            progress = getattr(video, "progress", 0)

            filled_length = int((progress / 100) * bar_length)
            bar = "=" * filled_length + "-" * (bar_length - filled_length)
            status_text = "Queued" if video.status == "queued" else "Processing"

            sys.stdout.write(f"{status_text}: [{bar}] {progress:.1f}%")
            sys.stdout.flush()
            time.sleep(2)

        # Move to next line after progress loop
        sys.stdout.write("")

        if video.status == "failed":
            message = getattr(
                getattr(video, "error", None), "message", "Video generation failed"
            )
            print(message)
            return

        print("Video generation completed:", video)
        print("Downloading video content...")

        content = openai.videos.download_content(video.id, variant="video")
        content.write_to_file(dst)

        print(f"Wrote video to {dst}")