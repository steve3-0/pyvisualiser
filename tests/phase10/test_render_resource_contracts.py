"""RenderContext/RenderTarget resource contracts using a deterministic fake GL context."""

import pytest

pytest.importorskip("moderngl")

from pyvisualiser.core.render import DisplayMetrics, PingPongBuffer, RenderContext, RenderTarget


class FakeResource:
    def __init__(self, size=None):
        self.size = size
        self.width = size[0] if size else None
        self.height = size[1] if size else None
        self.release_count = 0
        self.repeat_x = True
        self.repeat_y = True
        self.filter = None

    def write(self, data):
        self.data = data

    def release(self):
        self.release_count += 1

    def use(self):
        self.used = True

    def clear(self, *colour):
        self.cleared_to = colour


class FakeContext:
    def __init__(self):
        self.viewport = None
        self.buffers = []
        self.textures = []
        self.framebuffers = []

    def buffer(self, data):
        resource = FakeResource()
        self.buffers.append(resource)
        return resource

    def texture(self, size, components, dtype="f1"):
        resource = FakeResource(size)
        resource.components = components
        resource.dtype = dtype
        self.textures.append(resource)
        return resource

    def framebuffer(self, color_attachments):
        resource = FakeResource()
        resource.attachments = color_attachments
        self.framebuffers.append(resource)
        return resource

    def clear(self, *colour):
        self.cleared_to = colour


def test_render_context_resize_updates_logical_and_physical_viewport():
    gl = FakeContext()
    context = RenderContext(gl, DisplayMetrics(640, 200, dpi_scale=2.0))

    context.resize((800, 300))

    assert (context.width, context.height) == (800, 300)
    assert (context.physical_width, context.physical_height) == (1600, 600)
    assert gl.viewport == (0, 0, 1600, 600)


def test_render_target_allocates_at_scaled_size_and_updates_viewport():
    gl = FakeContext()
    target = RenderTarget(gl, size=(640, 200), scale=0.5)

    assert (target.width, target.height) == (320, 100)
    target.use()
    assert gl.viewport == (0, 0, 320, 100)

    target.resize((400, 100))
    assert (target.width, target.height) == (200, 50)


def test_render_target_never_allocates_zero_sized_texture():
    target = RenderTarget(FakeContext(), size=(0, 0), scale=0.5)
    assert (target.width, target.height) == (1, 1)


def test_ping_pong_swap_exchanges_read_and_write_targets():
    buffers = PingPongBuffer(FakeContext(), size=(64, 32))
    old_read, old_write = buffers.read, buffers.write

    buffers.swap()

    assert buffers.read is old_write
    assert buffers.write is old_read
