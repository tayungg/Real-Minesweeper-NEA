class Screen:
    #base screen

    def __init__(self, app):
        self.app = app

    def on_enter(self):
        #called every time the app switches to this screen
        pass

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, surface):
        pass
