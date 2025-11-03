import time
from google import genai
from google.genai import types

API_KEY = "AIzaSyA58OCoBXNj-ho1aj9RjY9i6VKIzbyOspI"
client = genai.Client(api_key=API_KEY)


PROMPT = """
- Scene: Urban park, side view, late afternoon sunlight; a single bright blue toy car moves along a paved brick path toward a gray park bench that partially blocks the line of sight.
- Action: The car passes behind the bench for about 1.5 seconds (occlusion). After emerging on the bench’s far side, it continues along the same straight path to the right.
- Visual cues: Ground texture, motion blur when visible, bench edge helps cue the straight trajectory before/after occlusion.
- Camera: Fixed, waist-high side angle; subtle parallax as the car moves.
- Length: 10 seconds
- Objective cue for evaluator: The car’s pre- and post-occlusion motion must align as a single continuous path.
"""
operation = client.models.generate_videos(
    model="veo-3.1-fast-generate-preview",
    prompt=PROMPT,
)

# Waiting for the video(s) to be generated
while not operation.done:
    time.sleep(20)
    operation = client.operations.get(operation)

generated_video = operation.result.generated_videos[0]
client.files.download(file=generated_video.video)
generated_video.video.save("veo3_video_a0.mp4")
