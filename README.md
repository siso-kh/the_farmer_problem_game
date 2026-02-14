# River Crossing Puzzle (Farmer, Wolf, Goat, Cabbage)

This is a web-based implementation of the classic river crossing puzzle using Flask (Python) for the backend and HTML/CSS/JavaScript for the frontend.

## Game Description
The player must help a farmer transport a wolf, a goat, and a cabbage across a river.
- The boat can only carry the farmer and one other item.
- The wolf cannot be left alone with the goat.
- The goat cannot be left alone with the cabbage.
- The farmer must be in the boat to sail.

## How to Run

1.  **Prerequisites**: Ensure you have Python installed. Use `pip` to install Flask if you haven't already:
    ```bash
    pip install flask
    ```

2.  **Start the Server**:
    Run the following command in the project directory:
    ```bash
    python app.py
    ```

3.  **Play**:
    Open your web browser and navigate to:
    `http://127.0.0.1:5000/`

## Project Structure & Code Explanation

### Backend
- **`app.py`**:
    - The main entry point for the Flask application.
    - Manages the global game state using variables (`current_game_state`).
    - Defines API endpoints:
        - `/`: Serves the `index.html` page.
        - `/api/state`: Returns the current positions of all characters.
        - `/api/move`: Handles a move request (validates and updates state).
        - `/api/reset`: Resets the game to the starting state.
        - `/api/hint`: Uses the DFS algorithm to find and return a solution path.

- **`functions.py`**:
    - Contains the core game logic and AI solver.
    - `State` Class: Represents the game state (positions of Farmer, Wolf, Goat, Cabbage). Checks for valid moves and losing conditions.
    - `Tree` Class: Used to build the state space tree for the solver.
    - `dfs_solutions`: A Depth-First Search algorithm that finds the sequence of moves to win the game.

### Frontend
- **`templates/index.html`**:
    - The main HTML file.
    - Defines the structure of the game (River, Banks, Boat, UI Controls).
    - Uses a `<template>` tag for dynamically creating game item elements.

- **`static/style.css`**:
    - Handles all styling to create the "Night Mode" aesthetic.
    - Uses Flexbox for layout (River and Banks).
    - Includes CSS transitions for the smooth boat sailing animation.
    - Implements glassmorphism effects for the UI panels.

- **`static/script.js`**:
    - Manages all client-side interaction.
    - **`init()`**: Starts/Resets the game.
    - **`renderState()`**: Updates the DOM to match the current backend state.
    - **`handleItemClick()`**: Logic for moving items between the bank and the boat. Includes "Auto-boarding" for the farmer.
    - **`performMove()`**: Sends the move to the backend and handles the response (Win/Loss).
    - **Keyboard Support**: Listens for the `Space` key to trigger the "Sail" action.
    - **Input Blocking**: Prevents user interaction when the game is over until "OK" is clicked.

## Features
- **Auto-Boarding**: If you select an animal to put in the boat, the Farmer automatically joins if there is space.
- **Hint System**: A "Help" button calculates the optimal solution and displays the steps.
- **Keyboard Controls**: Press `Space` to sail.
- **Responsive Animations**: Smooth transitions for the boat and items.
