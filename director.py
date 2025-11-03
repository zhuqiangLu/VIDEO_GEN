from openai import OpenAI 
import yaml 
import json
from itertools import permutations, islice
import os


API_KEY = os.getenv("OPENAI_API_KEY", "")
if not API_KEY:
    raise RuntimeError("OPENAI_API_KEY environment variable is not set")
NUM_EVENTS = 3
NUM_PROMPTS = 3
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

gpt_client = OpenAI(api_key=API_KEY)
# Basic text generation with gpt-5-nano
event_prompt = (
    "You are a harsh VLM examiner and now you are going to examine the VLM's temporal understanding ability."
    f"We would like to focus on the temporal spatial understanding ability of the VLM."
    "You may write a detail prompt for a perfect video generation model to generate videos that you consider challenging for the VLM."
    "The content should be normal, you should focus on designing spatial and temporal understanding ability of the VLM."
    """
        Here is the rule:
        - The video should be 10 seconds long.
        - You should prepare three videos for each test. 
        - Each test should focus on a specific temporal understanding ability.
    """
)

resp = gpt_client.responses.create(
    model="gpt-5-nano",
    input=event_prompt,
)
print(resp.output_text)

raise

events = json.loads(resp.output_text)

events = list(events.values())

print(events)

assert type(events) == list, "Events should be a list"


index_perms = list(islice(permutations(range(len(events))), 3))
index_perms = [list(p) for p in index_perms]


video_prompt_list = list()
for index_perm in index_perms:
    perm_events = [events[i] for i in index_perm]
    events_string = "".join([f"event {i}: {event}" for i, event in enumerate(perm_events)])
    video_prompt_prep = (
        "You are an video script writer and now you are going to use AI models to visulize your idea."
        f"You are going to combine the given events into a video"
        f"Here are the events: \n {events_string} \n"
        "Make sure the events in the descriptions must in the given order."
        f"You are going to write a prompt for a video of these events, the prompt should be a short description of the video."
        f"Here is an example of a prompt: \n"
        """
        Style: Hand-painted 2D/3D hybrid animation with soft brush textures, warm tungsten lighting, and a tactile, stop-motion feel. The aesthetic evokes mid-2000s storybook animation — cozy, imperfect, full of mechanical charm. Subtle watercolor wash and painterly textures; warm–cool balance in grade; filmic motion blur for animated realism.
        Inside a cluttered workshop, shelves overflow with gears, bolts, and yellowing blueprints. At the center, a small round robot sits on a wooden bench, its dented body patched with mismatched plates and old paint layers. Its large glowing eyes flicker pale blue as it fiddles nervously with a humming light bulb. The air hums with quiet mechanical whirs, rain patters on the window, and the clock ticks steadily in the background.
        Cinematography:
        Camera: medium close-up, slow push-in with gentle parallax from hanging tools
        Lens: 35 mm virtual lens; shallow depth of field to soften background clutter
        Lighting: warm key from overhead practical; cool spill from window for contrast
        Mood: gentle, whimsical, a touch of suspense
        Actions:
        - The robot taps the bulb; sparks crackle.
        - It flinches, dropping the bulb, eyes widening.
        - The bulb tumbles in slow motion; it catches it just in time.
        - A puff of steam escapes its chest — relief and pride.
        - Robot says quietly: Almost lost it… but I got it! 
        """
    )

    resp = gpt_client.responses.create(
        model="gpt-5-nano",
        input=video_prompt_prep,
    )
    video_prompt_list.append(resp.output_text)



for idx, video_prompt in enumerate(video_prompt_list):
    os.makedirs(f"video_{idx}", exist_ok=True)
    with open(f"video_{idx}/video_prompt.txt", "w") as f:
        f.write(video_prompt) 

    