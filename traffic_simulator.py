
import pygame
import random
import sys

from incident_manager import IncidentManager

# ==========================================
# SMARTFLOW AI - TRAFFIC SIMULATOR
# ==========================================

pygame.init()

# ------------------------------------------
# 1. WINDOW SETTINGS
# ------------------------------------------

WIDTH = 1100
HEIGHT = 720

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SmartFlow AI - Traffic Simulator")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 16)
title_font = pygame.font.SysFont("Arial", 27, bold=True)

# ------------------------------------------
# 2. COLOURS
# ------------------------------------------

GRASS = (48, 112, 59)
ROAD = (55, 57, 60)
WHITE = (240, 240, 240)
BLACK = (20, 20, 20)
RED = (225, 45, 45)
GREEN = (35, 205, 85)
YELLOW = (255, 210, 60)
BLUE = (55, 145, 230)
GREY = (150, 150, 150)
DARK_GREY = (35, 38, 42)

# ------------------------------------------
# 3. INTERSECTION SETTINGS
# ------------------------------------------

CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2

ROAD_WIDTH = 160

CAR_LENGTH = 48
CAR_WIDTH = 24

CAR_SPEED = 115  # pixels per second
CAR_GAP = 15

# Starting traffic volume
SPAWN_INTERVAL = 1.3

# ------------------------------------------
# 4. SIGNAL SETTINGS
# ------------------------------------------

MIN_GREEN = 8
MAX_GREEN = 25

ALL_RED_DURATION = 2
PEDESTRIAN_DURATION = 6

phase = "NS"
phase_timer = 0

next_phase = None
last_vehicle_phase = "NS"

pedestrian_requested = False
manual_switch_requested = False

# ------------------------------------------
# 5. SIMULATION SETTINGS
# ------------------------------------------

vehicles = {
    "N": [],
    "S": [],
    "E": [],
    "W": []
}

spawn_timer = 0

paused = False
simulation_speed = 1.0

# Lane blockage
blocked_lanes = {
    "N": False,
    "S": False,
    "E": False,
    "W": False
}

# Performance tracking
total_completed = 0
total_wait_time = 0.0

# Manual incident management (Stage 1 implementation)
incident_manager = IncidentManager()

# ------------------------------------------
# 6. VEHICLE CLASS
# ------------------------------------------

class Vehicle:

    CAR_COLOURS = [
        (190, 35, 35),
        (35, 90, 160),
        (230, 230, 220),
        (45, 45, 50),
        (170, 175, 185),
        (40, 110, 65),
        (190, 150, 50)
    ]

    def __init__(self, direction):

        self.direction = direction

        self.colour = random.choice(
            self.CAR_COLOURS
        )

        if direction == "N":
            self.progress = -60

        elif direction == "S":
            self.progress = -HEIGHT - 60

        elif direction == "W":
            self.progress = -60

        elif direction == "E":
            self.progress = -WIDTH - 60

        self.speed = CAR_SPEED

        self.wait_time = 0
        self.total_wait_time = 0

        self.is_waiting = False

        self.sprite = self.create_car_sprite()

    # --------------------------------------
    # CREATE VEHICLE GRAPHIC
    # --------------------------------------

    def create_car_sprite(self):

        car = pygame.Surface(
            (CAR_WIDTH + 10, CAR_LENGTH + 10),
            pygame.SRCALPHA
        )

        cx = car.get_width() // 2

        # Shadow
        pygame.draw.rect(
            car,
            (15, 15, 15, 80),
            (cx - 12, 9, 24, 47),
            border_radius=9
        )

        # Tyres
        tyre = (18, 20, 23)

        for x in [cx - 14, cx + 9]:

            pygame.draw.rect(
                car, tyre,
                (x, 15, 5, 12),
                border_radius=2
            )

            pygame.draw.rect(
                car, tyre,
                (x, 39, 5, 12),
                border_radius=2
            )

        # Main body
        body = [
            (cx - 9, 6),
            (cx + 9, 6),
            (cx + 13, 13),
            (cx + 13, 50),
            (cx + 9, 56),
            (cx - 9, 56),
            (cx - 13, 50),
            (cx - 13, 13)
        ]

        pygame.draw.polygon(
            car,
            self.colour,
            body
        )

        pygame.draw.polygon(
            car,
            (25, 25, 25),
            body,
            1
        )

        # Front windscreen
        pygame.draw.polygon(
            car,
            (65, 105, 130),
            [
                (cx - 9, 15),
                (cx + 9, 15),
                (cx + 8, 27),
                (cx - 8, 27)
            ]
        )

        # Rear windscreen
        pygame.draw.polygon(
            car,
            (65, 105, 130),
            [
                (cx - 8, 38),
                (cx + 8, 38),
                (cx + 9, 48),
                (cx - 9, 48)
            ]
        )

        # Headlights
        for x in [cx - 8, cx + 8]:

            pygame.draw.circle(
                car,
                (255, 245, 175),
                (x, 9),
                2
            )

        # Taillights
        for x in [cx - 8, cx + 8]:

            pygame.draw.circle(
                car,
                (225, 35, 35),
                (x, 54),
                2
            )

        return car

    # --------------------------------------
    # VEHICLE POSITION
    # --------------------------------------

    def get_position(self):

        if self.direction == "N":
            return CENTER_X - 32, self.progress

        elif self.direction == "S":
            return CENTER_X + 32, -self.progress

        elif self.direction == "W":
            return self.progress, CENTER_Y - 32

        elif self.direction == "E":
            return -self.progress, CENTER_Y + 32

    # --------------------------------------
    # DRAW VEHICLE
    # --------------------------------------

    def draw(self):

        x, y = self.get_position()

        rotations = {
            "N": 180,
            "S": 0,
            "W": 270,
            "E": 90
        }

        car_image = pygame.transform.rotate(
            self.sprite,
            rotations[self.direction]
        )

        car_rect = car_image.get_rect(
            center=(int(x), int(y))
        )

        screen.blit(car_image, car_rect)


# ------------------------------------------
# 7. STOP LINE POSITIONS
# ------------------------------------------

STOP_POSITIONS = {
    "N": CENTER_Y - ROAD_WIDTH // 2 - 15,
    "S": -(CENTER_Y + ROAD_WIDTH // 2 + 15),
    "W": CENTER_X - ROAD_WIDTH // 2 - 15,
    "E": -(CENTER_X + ROAD_WIDTH // 2 + 15)
}


# ------------------------------------------
# 8. TRAFFIC SIGNAL FUNCTIONS
# ------------------------------------------

def is_green(direction):

    if phase == "NS":
        return direction in ["N", "S"]

    if phase == "EW":
        return direction in ["E", "W"]

    return False


def begin_transition(destination):

    global phase
    global phase_timer
    global next_phase
    global last_vehicle_phase

    if phase in ["NS", "EW"]:
        last_vehicle_phase = phase

    next_phase = destination
    phase = "ALL_RED"
    phase_timer = 0


def update_signals(dt):

    global phase
    global phase_timer
    global next_phase
    global pedestrian_requested
    global manual_switch_requested

    phase_timer += dt

    # All-red clearance
    if phase == "ALL_RED":

        if phase_timer >= ALL_RED_DURATION:

            phase = next_phase
            phase_timer = 0

            if phase == "PED":
                pedestrian_requested = False

        return

    # Pedestrian crossing phase
    if phase == "PED":

        if phase_timer >= PEDESTRIAN_DURATION:

            destination = (
                "EW" if last_vehicle_phase == "NS"
                else "NS"
            )

            begin_transition(destination)

        return

    # Minimum green time
    if phase_timer < MIN_GREEN:
        return

    # Pedestrian request has priority
    if pedestrian_requested:

        begin_transition("PED")
        return

    # Manual signal switch
    if manual_switch_requested:

        destination = (
            "EW" if phase == "NS" else "NS"
        )

        manual_switch_requested = False
        begin_transition(destination)
        return

    # Maximum green time
    if phase_timer >= MAX_GREEN:

        destination = (
            "EW" if phase == "NS" else "NS"
        )

        begin_transition(destination)


# ------------------------------------------
# 9. VEHICLE SPAWNING
# ------------------------------------------

def spawn_vehicle(direction):

    if blocked_lanes[direction]:
        return

    if len(vehicles[direction]) >= 12:
        return

    # Avoid spawning vehicles too close together
    if vehicles[direction]:

        latest = max(
            car.progress
            for car in vehicles[direction]
        )

        if latest < -CAR_LENGTH - CAR_GAP:
            return

    vehicles[direction].append(
        Vehicle(direction)
    )


def generate_traffic(dt):

    global spawn_timer

    spawn_timer += dt

    if spawn_timer >= SPAWN_INTERVAL:

        direction = random.choice(
            ["N", "S", "E", "W"]
        )

        spawn_vehicle(direction)

        spawn_timer = 0


# ------------------------------------------
# 10. VEHICLE MOVEMENT
# ------------------------------------------

def update_vehicles(dt):

    global total_completed
    global total_wait_time

    for direction in ["N", "S", "E", "W"]:

        lane = sorted(
            vehicles[direction],
            key=lambda car: car.progress,
            reverse=True
        )

        for index, car in enumerate(lane):

            old_progress = car.progress

            movement = car.speed * dt

            allowed_progress = (
                car.progress + movement
            )

            # Maintain safe vehicle gaps
            if index > 0:

                vehicle_ahead = lane[index - 1]

                allowed_progress = min(
                    allowed_progress,
                    vehicle_ahead.progress
                    - CAR_LENGTH - CAR_GAP
                )

            # Stop at a simulated accident before considering the intersection.
            incident_stop = incident_manager.stop_progress_for(direction)

            if incident_stop is not None and car.progress <= incident_stop:
                allowed_progress = min(allowed_progress, incident_stop)

            # Stop at red lights or manually blocked lanes.
            if not is_green(direction) or blocked_lanes[direction]:

                stop_position = STOP_POSITIONS[direction]

                if car.progress <= stop_position:
                    allowed_progress = min(
                        allowed_progress,
                        stop_position
                    )

            car.progress = max(
                car.progress,
                allowed_progress
            )

            actual_movement = (
                car.progress - old_progress
            )

            # Waiting-time tracking
            if actual_movement < 0.1:

                car.is_waiting = True
                car.wait_time += dt
                car.total_wait_time += dt

            else:

                car.is_waiting = False
                car.wait_time = 0

        # Remove vehicles that leave the screen
        remaining = []

        for car in lane:

            x, y = car.get_position()

            outside = (
                x < -80 or x > WIDTH + 80
                or y < -80 or y > HEIGHT + 80
            )

            if outside:

                total_completed += 1
                total_wait_time += car.total_wait_time

            else:

                remaining.append(car)

        vehicles[direction] = remaining


# ------------------------------------------
# 11. TRAFFIC STATISTICS
# ------------------------------------------

def get_traffic_stats():

    stats = {}

    for direction in ["N", "S", "E", "W"]:

        stop_position = STOP_POSITIONS[direction]

        queue_length = sum(
            1
            for car in vehicles[direction]
            if car.is_waiting
            and stop_position - 250
            <= car.progress <= stop_position
        )

        stats[direction] = {
            "queue": queue_length,
            "vehicles": len(vehicles[direction]),
            "waiting": sum(
                car.wait_time
                for car in vehicles[direction]
            )
        }

    total_queue = sum(
        stats[d]["queue"]
        for d in stats
    )

    if incident_manager.active:
        incident_queue = stats[incident_manager.direction]["vehicles"]
        incident_manager.update_impact(incident_queue)

    total_vehicles = sum(
        stats[d]["vehicles"]
        for d in stats
    )

    average_wait = 0

    if total_completed > 0:
        average_wait = (
            total_wait_time / total_completed
        )

    return {
        "directions": stats,
        "total_queue": total_queue,
        "total_vehicles": total_vehicles,
        "throughput": total_completed,
        "average_wait": average_wait
    }


# ------------------------------------------
# 12. DRAW INTERSECTION
# ------------------------------------------

def draw_intersection():

    screen.fill(GRASS)

    # Roads
    pygame.draw.rect(
        screen,
        ROAD,
        (
            0,
            CENTER_Y - ROAD_WIDTH // 2,
            WIDTH,
            ROAD_WIDTH
        )
    )

    pygame.draw.rect(
        screen,
        ROAD,
        (
            CENTER_X - ROAD_WIDTH // 2,
            0,
            ROAD_WIDTH,
            HEIGHT
        )
    )

    # Centre lane markings
    for x in range(0, WIDTH, 65):

        pygame.draw.line(
            screen,
            WHITE,
            (x, CENTER_Y),
            (x + 32, CENTER_Y),
            2
        )

    for y in range(0, HEIGHT, 65):

        pygame.draw.line(
            screen,
            WHITE,
            (CENTER_X, y),
            (CENTER_X, y + 32),
            2
        )

    # Stop lines
    pygame.draw.line(
        screen, WHITE,
        (CENTER_X - 80, CENTER_Y - 95),
        (CENTER_X + 80, CENTER_Y - 95), 5
    )

    pygame.draw.line(
        screen, WHITE,
        (CENTER_X - 80, CENTER_Y + 95),
        (CENTER_X + 80, CENTER_Y + 95), 5
    )

    pygame.draw.line(
        screen, WHITE,
        (CENTER_X - 95, CENTER_Y - 80),
        (CENTER_X - 95, CENTER_Y + 80), 5
    )

    pygame.draw.line(
        screen, WHITE,
        (CENTER_X + 95, CENTER_Y - 80),
        (CENTER_X + 95, CENTER_Y + 80), 5
    )

    # Pedestrian crossing markings
    for offset in range(-60, 61, 20):

        pygame.draw.rect(
            screen, WHITE,
            (
                CENTER_X + offset,
                CENTER_Y - 115,
                12,
                12
            )
        )

        pygame.draw.rect(
            screen, WHITE,
            (
                CENTER_X + offset,
                CENTER_Y + 103,
                12,
                12
            )
        )

        pygame.draw.rect(
            screen, WHITE,
            (
                CENTER_X - 115,
                CENTER_Y + offset,
                12,
                12
            )
        )

        pygame.draw.rect(
            screen, WHITE,
            (
                CENTER_X + 103,
                CENTER_Y + offset,
                12,
                12
            )
        )


# ------------------------------------------
# 13. INCIDENT DISPLAY
# ------------------------------------------

def get_incident_position():
    """Convert the incident's lane progress into screen coordinates."""
    if not incident_manager.active:
        return None

    direction = incident_manager.direction
    progress = incident_manager.progress

    if direction == "N":
        return CENTER_X - 32, progress
    if direction == "S":
        return CENTER_X + 32, -progress
    if direction == "W":
        return progress, CENTER_Y - 32
    if direction == "E":
        return -progress, CENTER_Y + 32

    return None


def draw_incident():
    if not incident_manager.active:
        return

    position = get_incident_position()
    if position is None:
        return

    x, y = map(int, position)

    # Warning triangle and visible accident marker.
    pygame.draw.polygon(
        screen, (245, 145, 35),
        [(x, y - 28), (x - 25, y + 20), (x + 25, y + 20)]
    )
    pygame.draw.polygon(
        screen, BLACK,
        [(x, y - 28), (x - 25, y + 20), (x + 25, y + 20)], 3
    )
    pygame.draw.line(screen, BLACK, (x, y - 12), (x, y + 5), 5)
    pygame.draw.circle(screen, BLACK, (x, y + 12), 3)

    label = small_font.render("ACCIDENT", True, WHITE)
    label_bg = pygame.Rect(x - 48, y + 25, 96, 22)
    pygame.draw.rect(screen, (150, 25, 25), label_bg, border_radius=4)
    screen.blit(label, label.get_rect(center=label_bg.center))


# ------------------------------------------
# 13. DRAW TRAFFIC SIGNALS
# ------------------------------------------

def draw_signals():

    ns_colour = (
        GREEN if phase == "NS" else RED
    )

    ew_colour = (
        GREEN if phase == "EW" else RED
    )

    if phase == "ALL_RED":
        ns_colour = RED
        ew_colour = RED

    if phase == "PED":
        ns_colour = RED
        ew_colour = RED

    # North-South signal
    pygame.draw.circle(
        screen, ns_colour,
        (CENTER_X - 120, CENTER_Y - 120),
        17
    )

    # East-West signal
    pygame.draw.circle(
        screen, ew_colour,
        (CENTER_X + 120, CENTER_Y + 120),
        17
    )


# ------------------------------------------
# 14. DRAW DASHBOARD
# ------------------------------------------

def draw_dashboard():

    stats = get_traffic_stats()

    # Dashboard background
    panel = pygame.Surface(
        (315, 270),
        pygame.SRCALPHA
    )

    panel.fill((20, 25, 30, 225))

    screen.blit(panel, (15, 120))

    # Title
    title = title_font.render(
        "SMARTFLOW AI",
        True,
        WHITE
    )

    screen.blit(title, (25, 15))

    # Signal status
    status = font.render(
        "SIGNAL: " + phase,
        True,
        GREEN if phase in ["NS", "EW"] else YELLOW
    )

    screen.blit(status, (25, 55))

    # General information
    lines = [
        f"Vehicles on road: {stats['total_vehicles']}",
        f"Total queue: {stats['total_queue']}",
        f"Vehicles completed: {stats['throughput']}",
        f"Average completed wait: {stats['average_wait']:.1f}s",
        f"Traffic interval: {SPAWN_INTERVAL:.2f}s",
        f"Simulation speed: {simulation_speed:.1f}x"
    ]

    y = 135

    for line in lines:

        text = small_font.render(
            line,
            True,
            WHITE
        )

        screen.blit(text, (28, y))

        y += 29

    # Direction queues
    y += 8

    for direction in ["N", "S", "E", "W"]:

        direction_stats = stats["directions"][direction]

        line = (
            f"{direction}: "
            f"Queue {direction_stats['queue']} | "
            f"Cars {direction_stats['vehicles']}"
        )

        if blocked_lanes[direction]:
            line += " | BLOCKED"

        text = small_font.render(
            line,
            True,
            RED if blocked_lanes[direction] else WHITE
        )

        screen.blit(text, (28, y))

        y += 25

    # Incident status panel.
    if incident_manager.active:
        incident_line = (
            f"INCIDENT: {incident_manager.direction} | "
            f"{incident_manager.severity}"
        )
        incident_panel = pygame.Rect(755, 115, 320, 78)
        pygame.draw.rect(screen, (20, 25, 30), incident_panel, border_radius=8)
        pygame.draw.rect(screen, (220, 75, 55), incident_panel, 2, border_radius=8)

        incident_text = small_font.render(incident_line, True, (255, 120, 90))
        screen.blit(incident_text, (770, 128))

        authority_text = small_font.render(
            "Authority report: simulated only",
            True,
            YELLOW
        )
        screen.blit(authority_text, (770, 157))

    # Pedestrian request
    if pedestrian_requested:

        message = "PEDESTRIAN REQUEST WAITING"

        text = small_font.render(
            message,
            True,
            YELLOW
        )

        screen.blit(text, (25, 410))


# ------------------------------------------
# 15. DRAW INSTRUCTIONS
# ------------------------------------------

def draw_instructions():

    instructions = [
        "SPACE: Request signal switch",
        "C: Request pedestrian crossing",
        "A: Trigger accident on East approach",
        "D: Clear active accident",
        "S: Save simulated incident report",
        "1: Block/unblock North lane",
        "2: Block/unblock South lane",
        "3: Block/unblock East lane",
        "4: Block/unblock West lane",
        "+ / -: Increase/decrease traffic",
        "P: Pause / Resume",
        "UP / DOWN: Simulation speed",
        "R: Reset simulation",
        "ESC: Exit"
    ]

    y = HEIGHT - 265

    for instruction in instructions:

        text = small_font.render(
            instruction,
            True,
            WHITE
        )

        screen.blit(text, (20, y))

        y += 22


# ------------------------------------------
# 16. RESET SIMULATION
# ------------------------------------------

def reset_simulation():

    global phase
    global phase_timer
    global next_phase
    global last_vehicle_phase
    global pedestrian_requested
    global manual_switch_requested
    global spawn_timer
    global total_completed
    global total_wait_time

    for direction in vehicles:
        vehicles[direction].clear()

    for direction in blocked_lanes:
        blocked_lanes[direction] = False

    phase = "NS"
    phase_timer = 0

    next_phase = None
    last_vehicle_phase = "NS"

    pedestrian_requested = False
    manual_switch_requested = False

    spawn_timer = 0

    total_completed = 0
    total_wait_time = 0

    incident_manager.clear()

    # Restore initial traffic volume
    global SPAWN_INTERVAL
    SPAWN_INTERVAL = 1.3


# ------------------------------------------
# 17. MAIN LOOP
# ------------------------------------------

running = True

while running:

    real_dt = clock.tick(60) / 1000

    dt = real_dt * simulation_speed

    # --------------------------------------
    # INPUT EVENTS
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                manual_switch_requested = True

            elif event.key == pygame.K_c:
                pedestrian_requested = True

            elif event.key == pygame.K_a:
                # Manual demonstration trigger: accident on East approach.
                incident_manager.trigger("E")

            elif event.key == pygame.K_d:
                incident_manager.clear()

            elif event.key == pygame.K_s:
                incident_manager.save_report()

            elif event.key == pygame.K_p:
                paused = not paused

            elif event.key == pygame.K_r:
                reset_simulation()

            elif event.key == pygame.K_1:
                blocked_lanes["N"] = not blocked_lanes["N"]

            elif event.key == pygame.K_2:
                blocked_lanes["S"] = not blocked_lanes["S"]

            elif event.key == pygame.K_3:
                blocked_lanes["E"] = not blocked_lanes["E"]

            elif event.key == pygame.K_4:
                blocked_lanes["W"] = not blocked_lanes["W"]

            elif event.key in [
                pygame.K_PLUS,
                pygame.K_EQUALS,
                pygame.K_KP_PLUS
            ]:

                SPAWN_INTERVAL = max(
                    0.35,
                    SPAWN_INTERVAL - 0.15
                )

            elif event.key in [
                pygame.K_MINUS,
                pygame.K_KP_MINUS
            ]:

                SPAWN_INTERVAL = min(
                    3.0,
                    SPAWN_INTERVAL + 0.15
                )

            elif event.key == pygame.K_UP:

                simulation_speed = min(
                    3.0,
                    simulation_speed + 0.25
                )

            elif event.key == pygame.K_DOWN:

                simulation_speed = max(
                    0.25,
                    simulation_speed - 0.25
                )

    # --------------------------------------
    # UPDATE SIMULATION
    # --------------------------------------

    if not paused:

        generate_traffic(dt)

        update_signals(dt)

        update_vehicles(dt)

    # --------------------------------------
    # DRAW SIMULATION
    # --------------------------------------

    draw_intersection()

    draw_signals()

    # Draw all vehicles
    for lane in vehicles.values():

        for car in lane:
            car.draw()

    draw_incident()
    draw_dashboard()

    draw_instructions()

    # Pause overlay
    if paused:

        pause_text = title_font.render(
            "SIMULATION PAUSED",
            True,
            YELLOW
        )

        screen.blit(
            pause_text,
            (WIDTH // 2 - 140, 30)
        )

    pygame.display.flip()


# ------------------------------------------
# 18. EXIT
# ------------------------------------------

pygame.quit()
sys.exit()
