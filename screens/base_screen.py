class Screen:
    # base screen

    def __init__(self, app):
        self.app = app

    def on_enter(self):
        # called every time the app switches to this screen
        self.layout()

    def on_resize(self):
        # called when the window is resized / fullscreen is toggled
        self.layout()

    def layout(self):
        # subclasses recalculate widget positions here
        pass

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, surface):
        pass
