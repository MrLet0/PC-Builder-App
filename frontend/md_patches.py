from kivymd.uix.behaviors.ripple_behavior import M3CommonRipple


def _init_without_fbo(self):
    self.fbo = None
    self._phase = 0.0
    self.ripple_pos = (0, 0)


def disable_gpu_ripple():
    M3CommonRipple.init_fbos = _init_without_fbo
    M3CommonRipple.call_ripple_animation_methods = lambda self, touch: None
    M3CommonRipple.lay_canvas_instructions = lambda self: None
