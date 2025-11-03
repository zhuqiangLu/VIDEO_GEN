
import requests
import json
from typing import Dict, Any, Optional, Union
import os
import threading
import time
from collections import defaultdict
class CurlWrapper:
    """A curl-like wrapper class for making HTTP requests."""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        default_headers: Optional[Dict[str, str]] = None,
        timeout: int = 30,
        verify: bool = True
    ):
        """
        Initialize the CurlWrapper.
        
        Args:
            base_url: Optional base URL for all requests
            default_headers: Default headers to include in all requests
            timeout: Request timeout in seconds
            verify: Whether to verify SSL certificates
        """
        self.base_url = base_url
        self.default_headers = default_headers or {}
        self.timeout = timeout
        self.verify = verify
        self.session = requests.Session()
    
    def _build_url(self, url: str) -> str:
        """Build the full URL if base_url is set."""
        if self.base_url:
            return f"{self.base_url.rstrip('/')}/{url.lstrip('/')}"
        return url
    
    def _prepare_headers(self, headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """Merge default headers with request-specific headers."""
        merged_headers = self.default_headers.copy()
        if headers:
            merged_headers.update(headers)
        return merged_headers
    
    def _prepare_data(
        self,
        data: Optional[Union[Dict, str, bytes]] = None,
        json_data: Optional[Dict] = None
    ) -> tuple[Optional[Union[Dict, str, bytes]], Optional[str]]:
        """Prepare request data and content type."""
        if json_data is not None:
            return json_data, 'application/json'
        return data, None
    
    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Union[Dict, str, bytes]] = None,
        json_data: Optional[Dict] = None,
        params: Optional[Dict[str, Any]] = None,
        timeout: Optional[int] = None,
        **kwargs
    ) -> requests.Response:
        """
        Make a generic HTTP request.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            url: Request URL
            headers: Request headers
            data: Request body data
            json_data: JSON data to send (will be automatically serialized)
            params: URL query parameters
            timeout: Request timeout (overrides default)
            **kwargs: Additional arguments passed to requests.request
        
        Returns:
            requests.Response object
        """
        full_url = self._build_url(url)
        merged_headers = self._prepare_headers(headers)
        request_data, content_type = self._prepare_data(data, json_data)
        
        if content_type and content_type not in merged_headers.get('Content-Type', ''):
            merged_headers['Content-Type'] = content_type
        
        if json_data is not None:
            request_data = json.dumps(json_data)
        
        response = self.session.request(
            method=method.upper(),
            url=full_url,
            headers=merged_headers,
            data=request_data if not json_data else None,
            json=json_data if json_data else None,
            params=params,
            timeout=timeout or self.timeout,
            verify=self.verify,
            **kwargs
        )
        
        return response
    
    def get(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> requests.Response:
        """Make a GET request."""
        return self.request('GET', url, headers=headers, params=params, **kwargs)
    
    def post(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Union[Dict, str, bytes]] = None,
        json_data: Optional[Dict] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> requests.Response:
        """Make a POST request."""
        return self.request('POST', url, headers=headers, data=data, json_data=json_data, params=params, **kwargs)
    
    def put(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Union[Dict, str, bytes]] = None,
        json_data: Optional[Dict] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> requests.Response:
        """Make a PUT request."""
        return self.request('PUT', url, headers=headers, data=data, json_data=json_data, params=params, **kwargs)
    
    def delete(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> requests.Response:
        """Make a DELETE request."""
        return self.request('DELETE', url, headers=headers, params=params, **kwargs)
    
    def patch(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Union[Dict, str, bytes]] = None,
        json_data: Optional[Dict] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> requests.Response:
        """Make a PATCH request."""
        return self.request('PATCH', url, headers=headers, data=data, json_data=json_data, params=params, **kwargs)
    
    def set_auth(self, token: str, auth_type: str = 'Bearer'):
        """Set default authorization header."""
        self.default_headers['Authorization'] = f'{auth_type} {token}'
    
    def set_header(self, key: str, value: str):
        """Set a default header."""
        self.default_headers[key] = value
    
    def remove_header(self, key: str):
        """Remove a default header."""
        self.default_headers.pop(key, None)
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - close session."""
        self.session.close()


# 注意：如果使用中国大陆（北京）地域的模型，需要将url替换为：https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis

# Example: Using CurlWrapper to make the same request as the curl command above
"""
client = CurlWrapper()
response = client.post(
    url='https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis',
    headers={
        'X-DashScope-Async': 'enable',
        'Authorization': f'Bearer {DASHSCOPE_API_KEY}',
    },
    json_data={
        "model": "wan2.5-t2v-preview",
        "input": {
            "prompt": "Shot from a low angle, in a medium close-up, with warm tones, mixed lighting (the practical light from the desk lamp blends with the overcast light from the window), side lighting, and a central composition. In a classic detective office, wooden bookshelves are filled with old case files and ashtrays. A green desk lamp illuminates a case file spread out in the center of the desk. A fox, wearing a dark brown trench coat and a light gray fedora, sits in a leather chair, its fur crimson, its tail resting lightly on the edge, its fingers slowly turning yellowed pages. Outside, a steady drizzle falls beneath a blue sky, streaking the glass with meandering streaks. It slowly raises its head, its ears twitching slightly, its amber eyes gazing directly at the camera, its mouth clearly moving as it speaks in a smooth, cynical voice: 'The case was cold, colder than a fish in winter. But every chicken has its secrets, and I, for one, intended to find them '"
        },
        "parameters": {
            "size": "832*480",
            "prompt_extend": True,
            "duration": 10,
            "audio": True
        }
    }
)
print(response.status_code)
print(response.json())
"""


class WANGenerator:
    def __init__(self, api_key, 
                 wan_url='https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis',
                 wan_model='wan2.5-t2v-preview',
                 video_size='832*480',
                 duration=10,
                 audio=False,
                 prompt_extend=False,
                 max_task_pool_size=20,
                 output_dir=None,
                 poll_interval_seconds: int = 5,
                 auto_start_background: bool = True):
        self.wan_url = wan_url
        self.wan_model = wan_model
        self.video_size = video_size
        self.duration = duration
        self.audio = audio
        self.prompt_extend = prompt_extend
        self.client = CurlWrapper()
        self.api_key = api_key
        self.task_pool = defaultdict(str)
        self._task_pool_lock = threading.Lock()
        self.max_task_pool_size = max_task_pool_size
        if output_dir is None:
            self.output_dir = f"./{self.wan_model}"
        else:
            self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.poll_interval_seconds = poll_interval_seconds
        self._stop_event = threading.Event()
        self._worker_thread: Optional[threading.Thread] = None

        # note that 1 video = 3 yuan
        if auto_start_background:
            self.start_background_worker()
    
    def submit_gen_job(self, prompt):
        with self._task_pool_lock:
            current_pool_size = len(self.task_pool)
        if current_pool_size >= self.max_task_pool_size:
            print("Task pool is full, please wait for the task to be completed...")
            return False
        response = self.client.post(
                url=self.wan_url,
                headers={
                    'X-DashScope-Async': 'enable',
                    'Authorization': f'Bearer {self.api_key}',
                },
                json_data={
                    "model": self.wan_model,
                        "input": {
                            "prompt": prompt
                    },
                    "parameters": {
                        "size": self.video_size,
                        "prompt_extend": self.prompt_extend,
                        "duration": self.duration,
                        "audio": self.audio
                    }
                }
            )

        task_id = response.json()['output']['task_id']
        status = response.json()['output']['task_status']
        if status == 'PENDING' or status == 'RUNNING':
            with self._task_pool_lock:
                self.task_pool[task_id] = status

            print(f"Task {task_id} submitted successfully")
        else:
            print(f"Task {task_id} submitted failed, please check the task status and try again..., returning status: {status}")
            
        

    def _check_task_status(self, task_id):
        response = self.client.get(
            url=f'https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}',
            headers={
                'Authorization': f'Bearer {self.api_key}',
            },
        )
        return response.json()['output']['task_status']


    def _download_video(self, task_id):
        response = self.client.get(
            url=f'https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}',
            headers={
                'Authorization': f'Bearer {self.api_key}',
            },
        )


        status = response.json()['output']['task_status']
        if status == 'FAILED' or status == 'CANCELED' or status == 'UNKNOWN':
            print(f"Task {task_id} failed, please check the task status and try again...")
            return False

        if status == 'SUCCEEDED':
            # Try to locate a direct media URL in task details

            

            sub_dir = os.path.join(self.output_dir, task_id)
            os.makedirs(sub_dir, exist_ok=True)
            filename = os.path.join(sub_dir, 'video.mp4')
            video_url = response.json()['output']['video_url']

            # Stream the media file
            media_resp = self.client.get(
                url=video_url,
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                },
                stream=True
            )
            with open(filename, "wb") as f:
                for chunk in media_resp.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)

            with open(os.path.join(sub_dir, 'status.json'), "w") as f:
                json.dump(response.json(), f)
            print(f'Download complete! for task {task_id}')
            return True 
        else:
            print(f"Task {task_id} ended with status: {status}")
            with self._task_pool_lock:
                self.task_pool.pop(task_id, None)
            return False
            
            

            


    def _process_task_pool_once(self):
        with self._task_pool_lock:
            task_ids = list(self.task_pool.keys())
        for task_id in task_ids:
            try:
                status = self._check_task_status(task_id)
            except Exception as e:
                # Keep the task for retry on transient errors
                print(f"Check status failed for {task_id}: {e}")
                continue

            if status == 'SUCCEEDED':
                ok = self._download_video(task_id)
                with self._task_pool_lock:
                    self.task_pool.pop(task_id, None)
                if not ok:
                    print(f"Download failed for {task_id}")
            elif status in ('FAILED', 'CANCELED', 'UNKNOWN'):
                print(f"Task {task_id} ended with status: {status}")
                with self._task_pool_lock:
                    self.task_pool.pop(task_id, None)
            else:
                with self._task_pool_lock:
                    self.task_pool[task_id] = status

    def _worker_loop(self):
        while not self._stop_event.is_set():
            try:
                self._process_task_pool_once()
            except Exception as e:
                print(f"Background worker error: {e}")
            self._stop_event.wait(self.poll_interval_seconds)

    def start_background_worker(self):
        if self._worker_thread and self._worker_thread.is_alive():
            return
        self._stop_event.clear()
        self._worker_thread = threading.Thread(target=self._worker_loop, name="WANGeneratorWorker", daemon=True)
        self._worker_thread.start()

    def stop_background_worker(self, join: bool = False):
        self._stop_event.set()
        if join and self._worker_thread:
            self._worker_thread.join()

    def remove_task(self, task_id: str) -> bool:
        """Remove a task from the pool by id. Returns True if removed."""
        with self._task_pool_lock:
            return self.task_pool.pop(task_id, None) is not None

    def prune_finished_or_failed(self, recheck: bool = False) -> Dict[str, str]:
        """
        Remove tasks that are finished or failed from the pool.

        Args:
            recheck: If True, query the API for latest status before pruning.

        Returns:
            A mapping of removed task_id -> final_status
        """
        terminal_statuses = {"SUCCEEDED", "FAILED", "CANCELED", "UNKNOWN"}

        with self._task_pool_lock:
            items = list(self.task_pool.items())

        removed: Dict[str, str] = {}
        for task_id, cached_status in items:
            status = cached_status
            if recheck:
                try:
                    status = self._check_task_status(task_id)
                except Exception as e:
                    print(f"Recheck failed for {task_id}: {e}")
                    continue

            if status in terminal_statuses:
                if status == "SUCCEEDED":
                    try:
                        self._download_video(task_id)
                    except Exception as e:
                        print(f"Download on prune failed for {task_id}: {e}")
                with self._task_pool_lock:
                    self.task_pool.pop(task_id, None)
                removed[task_id] = status

        return removed


prompt_1 = """
- Scene: Urban park, side view, late afternoon sunlight; a single bright blue toy car moves along a paved brick path toward a gray park bench that partially blocks the line of sight.
- Action: The car passes behind the bench for about 1.5 seconds (occlusion). After emerging on the bench’s far side, it continues along the same straight path to the right.
- Visual cues: Ground texture, motion blur when visible, bench edge helps cue the straight trajectory before/after occlusion.
- Camera: Fixed, waist-high side angle; subtle parallax as the car moves.
- Length: 10 seconds
- Objective cue for evaluator: The car’s pre- and post-occlusion motion must align as a single continuous path.
"""

prompt_2 = """
- Scene: Indoor corridor with white walls; a translucent curtain can slide left-right across the frame.
- Action: A small black quadcopter flies left-to-right; the curtain occludes the drone twice (opening and closing) as it traverses the hallway. After the curtain’s second occlusion, the drone reappears continuing along its path.
- Visual cues: Smooth drone motion; curtain edges create brief occlusion pockets; no additional objects that could confuse path.
- Camera: Overhead/parallel to corridor ceiling angle for a stable aerial-like view.
- Length: 10 seconds
- Objective cue for evaluator: The drone’s pre- and post-occlusion positions align to a single continuous flight path.
"""

prompt_3 = """
- Scene: Street alley at dusk; a red bicycle moves behind a parked white delivery van along the curb.
- Action: As the van nudges forward, the bike becomes fully occluded for a short interval (about 2 seconds). The bike reappears around a slight corner and continues along the same street direction.
- Visual cues: Street lamps, pavement texture, van shadow contracting/expanding to emphasize continuity.
- Camera: Slightly tilted side-angle following the line of movement.
- Length: 10 seconds
- Objective cue for evaluator: The bike’s motion before/after occlusion is a continuous trajectory; the occlusion should not imply a change of path.
"""

prompt_4 = """
- Scene: Overhead view of a kitchen counter; two color blocks (red and blue) sit on a shelf.
- Action: A first block is gently placed on the shelf between 0–2 seconds; a second block is placed between 2–4 seconds. The final arrangement shows both blocks on the shelf in a left-to-right order reflecting placement order.
- Visual cues: Subtle footprints/dust on the shelf, tiny shadows cast by each block, slight difference in block alignment after placement.
- Camera: Top-down, fixed, no pan; 10 seconds
- Length: 10 seconds
- Objective cue for evaluator: The sequence of placements is inferable from spatial cues and subtle ambient changes, not explicit text.
"""

prompt_5 = """
- Scene: Art studio with a horizontal worktable and a single canvas on an easel.
- Action: A blue brush stroke is applied first along a diagonal; a yellow stroke is applied later and overlaps the blue stroke slightly. The canvas remains visible throughout.
- Visual cues: Edges of brush strokes, drying texture, layering order visible in the overlap region.
- Camera: Slight oblique angle focusing on the canvas; 10 seconds
- Length: 10 seconds
- Objective cue for evaluator: The order of strokes must be inferred from layering and brush-edge cues, not from any on-screen labels.
"""

if __name__ == "__main__":
    wan_gen = WANGenerator(api_key="sk-85c99a4363794816abecb60eedb0834b")
    wan_gen.submit_gen_job(prompt_1)
    wan_gen.submit_gen_job(prompt_2)
    # wan_gen.submit_gen_job(prompt_3)
    # wan_gen.submit_gen_job(prompt_4)
    # wan_gen.submit_gen_job(prompt_5)

    while len(wan_gen.task_pool) > 0:
        time.sleep(20)
        print(f"Task pool size: {len(wan_gen.task_pool)}")
    wan_gen.stop_background_worker(join=True)
        

        


