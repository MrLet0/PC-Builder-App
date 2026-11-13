from kivymd.uix.chip import MDChip


class FilterChip(MDChip):
    """Чип-фильтр: обычное нажатие включает/выключает фильтр."""

    _was_active = False

    def on_press(self, *args):
        self._was_active = self.active
        super().on_press(*args)

    def on_release(self, *args):
        super().on_release(*args)
        self.active = not self._was_active
