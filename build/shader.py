"""Run the shader the way astral frames it, and save a video or one picture.

python shader.py path/to/astral/crates/graphics/src/shader.rs OUT.png SECONDS
python shader.py path/to/astral/crates/graphics/src/shader.rs OUT.mp4 SECONDS path/to/ffmpeg
"""
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np
import wgpu
from PIL import Image

PART = Path(__file__).parent.parent / "bundles" / "miyu" / "shader"
W, H, FPS = 384, 832, 24
GROUND = np.array((0x15, 0x0F, 0x13), np.float32)
frame = re.search(r'const FRAME: &str = "(.*?)\n";', Path(sys.argv[1]).read_text("utf-8"), re.S).group(1)
spec = tomllib.loads((PART / "manifest.toml").read_text("utf-8"))
source = (PART / "shader.wgsl").read_text("utf-8")
assert len(source.encode()) <= 16 * 1024 and len(spec["colors"]) <= 4

device = wgpu.gpu.request_adapter_sync().request_device_sync()
module = device.create_shader_module(code=source + frame)
target = device.create_texture(size=(W, H, 1), format="rgba8unorm", usage=wgpu.TextureUsage.RENDER_ATTACHMENT | wgpu.TextureUsage.COPY_SRC)
pipe = device.create_render_pipeline(
    layout="auto", vertex={"module": module, "entry_point": "vs_main"}, primitive={"topology": "triangle-list"},
    fragment={"module": module, "entry_point": "fs_main", "targets": [{"format": "rgba8unorm"}]})
buffer = device.create_buffer(size=80, usage=wgpu.BufferUsage.UNIFORM | wgpu.BufferUsage.COPY_DST)
group = device.create_bind_group(layout=pipe.get_bind_group_layout(0), entries=[{"binding": 0, "resource": {"buffer": buffer}}])


def draw(time):
    colors = [[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1] for c in spec["colors"]]
    colors += [[0, 0, 0, 1]] * (4 - len(colors))
    device.queue.write_buffer(buffer, 0, np.array([[time * spec["speed"], len(spec["colors"]), spec["speed"], 0], *colors], np.float32).tobytes())
    encoder = device.create_command_encoder()
    p = encoder.begin_render_pass(color_attachments=[{"view": target.create_view(), "load_op": "clear", "store_op": "store", "clear_value": (0, 0, 0, 0)}])
    p.set_pipeline(pipe)
    p.set_bind_group(0, group)
    p.draw(3)
    p.end()
    device.queue.submit([encoder.finish()])
    raw = device.queue.read_texture({"texture": target}, {"bytes_per_row": W * 4, "rows_per_image": H}, (W, H, 1))
    got = np.frombuffer(raw, np.uint8).reshape(H, W, 4).astype(np.float32)
    k = spec["opacity"]
    return (got[..., :3] * k + GROUND * (1 - got[..., 3:] / 255 * k)).clip(0, 255).astype(np.uint8)


out, seconds = sys.argv[2], float(sys.argv[3])
if out.endswith(".png"):
    Image.fromarray(draw(seconds)).save(out)
else:
    video = subprocess.Popen([sys.argv[4], "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(seconds * FPS)):
        video.stdin.write(draw(20 + i / FPS).tobytes())
    video.stdin.close()
    sys.exit(video.wait())
