from level_1.level_1_logic import Level1State
from level_2.level_2_logic import Level2State
from level_1.level_1_logic import Level1Controller
from level_2.level_2_logic import Level2Controller
import pygame
import sys
from level_1.level_1_ui import Level1UI
from level_2.level_2_ui import Level2UI
from auth_ui import AuthUI

def main():
    pygame.init()

    # 1. Start with Authentication
    auth = AuthUI()
    username, user_data = auth.display() # Returns (name, progress_dict)

    # 2. Initialize Game State from Database
    level2_state = None
    if user_data and user_data.get("level") == 2:
        # If user was on Level 2, skip Level 1 initialization
        current_level = 2
        level1_state = Level1State() # Still needed for Level 2 constructor
        level2_state = Level2State(level1_state)
        # Inject saved data
        level2_state.matrix = user_data["matrix"]
        level2_state.score = user_data["score"]
        level2_state.cur_num = user_data["cur_num"]
        level2_state.last_coords = user_data.get("last_coords", [-1, -1])
        level2_state.move_stack = user_data.get("move_stack", [])
    else:
        current_level = 1
        level1_state = Level1State()
        if user_data: # If returning Level 1 player
            level1_state.matrix = user_data["matrix"]
            level1_state.score = user_data["score"]
            level1_state.cur_num = user_data["cur_num"]
            level1_state.last_coords = user_data.get("last_coords", [-1, -1])
            level1_state.move_stack = user_data.get("move_stack", [])

    while True:
        if current_level == 1:
            ui = Level1UI(level1_state, authenticated_user=username)
        else:
            if level2_state is None:
                level2_state = Level2State(level1_state)
            ui = Level2UI(level2_state, authenticated_user=username)

        result = ui.display()

        if result == "quit":
            break

        # Logic for loading game from level 1 state to level 2 state and vice versa.
        if isinstance(result, tuple):
            cmd, payload = result

            if cmd == "switch_to_level2":
                path = payload
                level2_state = Level2State(level1_state)
                level2_controller = Level2Controller(level2_state)
                level2_controller.load_game(path)
                current_level = 2

            if cmd == "switch_to_level1":
                path = payload
                level1_state = Level1State()
                level1_controller = Level1Controller(level1_state)
                level1_controller.load_game(path)
                current_level = 1

if __name__ == "__main__":
    main()