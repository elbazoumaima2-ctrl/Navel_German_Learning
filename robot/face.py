
import pygame
import math


class NavelFace:

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((600, 450))
        pygame.display.set_caption("Navel Simulator")

        self.background = (16, 24, 32)
        self.color = (117, 230, 209)

        self.emotion = "neutral"
        self.speaking = False

        self.font = pygame.font.SysFont("Arial", 24)
        self.clock = pygame.time.Clock()

    def set_emotion(self, emotion):
        self.emotion = emotion

    def set_speaking(self, speaking):
        self.speaking = speaking

    def draw(self):

        self.screen.fill(self.background)
        color = self.color

        # Eyes
        if self.emotion == "happy":

            for x in (120, 380):
                pygame.draw.arc(
                    self.screen, color,
                    (x, 100, 100, 100),
                    0, math.pi, 10
                )

        elif self.emotion == "thinking":

            for x in (160, 420):
                pygame.draw.ellipse(
                    self.screen, color,
                    (x, 80, 70, 100)
                )

        elif self.emotion == "surprised":

            for x in (120, 380):
                pygame.draw.ellipse(
                    self.screen, color,
                    (x, 80, 100, 140)
                )

        else:

            for x in (130, 390):
                pygame.draw.ellipse(
                    self.screen, color,
                    (x, 120, 80, 100)
                )

        # Animated mouth while speaking
        if self.speaking:

            time = pygame.time.get_ticks() / 1000

            height = int(
                15 + 40 * abs(math.sin(time * 12))
            )

            pygame.draw.ellipse(
                self.screen, color,
                (260, 270 - height // 2, 80, height)
            )

        elif self.emotion == "happy":

            pygame.draw.arc(
                self.screen, color,
                (240, 220, 120, 90),
                math.pi, 2 * math.pi, 8
            )

        elif self.emotion == "surprised":

            pygame.draw.ellipse(
                self.screen, color,
                (275, 245, 50, 65), 7
            )

        elif self.emotion == "thinking":

            pygame.draw.line(
                self.screen, color,
                (270, 270), (330, 270), 7
            )

        else:

            pygame.draw.arc(
                self.screen, color,
                (260, 240, 80, 40),
                math.pi, 2 * math.pi, 5
            )

        # Display current state
        labels = {
            "neutral": "Ich bin bereit",
            "listening": "Ich höre dir zu ...",
            "thinking": "Ich denke nach ...",
            "happy": "Sehr gut!",
            "surprised": "Oh, interessant!"
        }

        status = (
            "Ich spreche ..."
            if self.speaking
            else labels.get(self.emotion, "")
        )

        text = self.font.render(status, True, color)

        self.screen.blit(
            text, text.get_rect(center=(300, 390))
        )

        pygame.display.flip()

    def run(self):

        running = True

        while running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_SPACE:
                        self.speaking = not self.speaking

                    elif event.key == pygame.K_h:
                        self.emotion = "happy"

                    elif event.key == pygame.K_t:
                        self.emotion = "thinking"

                    elif event.key == pygame.K_n:
                        self.emotion = "neutral"

                    elif event.key == pygame.K_s:
                        self.emotion = "surprised"

                    elif event.key == pygame.K_l:
                        self.emotion = "listening"

            self.draw()
            self.clock.tick(30)

        pygame.quit()


if __name__ == "__main__":
    face = NavelFace()
    face.run()
