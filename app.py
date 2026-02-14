from flask import Flask, render_template, jsonify, request
from functions import State, Tree, dfs_solutions, state_signature

app = Flask(__name__)

# Store current game state in memory (for simplicity, global variable. 
# In a real app, use session or database)
current_game_state = None

def init_game():
    global current_game_state
    current_game_state = State(State.initial_state)

@app.route('/')
def index():
    init_game()
    return render_template('index.html')

@app.route('/api/state')
def get_state():
    global current_game_state
    if current_game_state is None:
        init_game()
    
    return jsonify({
        "east": list(current_game_state.state["east"]),
        "west": list(current_game_state.state["west"]),
        "boat_location": current_game_state.location(),
        "is_finished": current_game_state.is_finished(),
        "is_lost": current_game_state.is_wrong(set())
    })

@app.route('/api/move', methods=['POST'])
def move():
    global current_game_state
    if current_game_state is None:
        init_game()
        
    data = request.json
    items_to_move = data.get('items', []) # List of items to move with farmer
    
    # Logic in functions.py handles one item + farmer or farmer alone.
    # The frontend allows up to 2 items in boat (Farmer + 1 other).
    # So 'items_to_move' should contain at most 1 item other than farmer.
    # If farmer is moving alone, items_to_move is empty or just ['farmer'].
    
    # We need to determine the move.
    # If items_to_move is empty, it's just the farmer.
    # If it has 1 item (e.g., 'goat'), it's farmer+goat.
    
    other_item = None
    for item in items_to_move:
        if item != 'farmer':
            other_item = item
            break
    
    element_to_move = other_item if other_item else "farmer"
    
    # Current location
    origin = current_game_state.location()
    destination = "west" if origin == "east" else "east"
    
    # Use Tree class to validate and generate new state
    temp_tree = Tree(current_game_state)
    new_node = temp_tree.get_new_state(destination, element_to_move)
    
    if new_node is None:
        return jsonify({"success": False, "error": "Invalid move"}), 400
        
    current_game_state = new_node.state
    
    lost = current_game_state.is_wrong(set())
    won = current_game_state.is_finished()
    
    return jsonify({
        "success": True,
        "east": list(current_game_state.state["east"]),
        "west": list(current_game_state.state["west"]),
        "boat_location": current_game_state.location(),
        "is_finished": won,
        "is_lost": lost
    })

@app.route('/api/reset', methods=['POST'])
def reset():
    init_game()
    return jsonify({"success": True})

@app.route('/api/hint')
def hint():
    # Use DFS to find solution from current state
    if current_game_state is None:
        init_game()
        
    # We need to construct a Tree node from current state to start search
    root = Tree(current_game_state)
    
    # CRITICAL FIX: We must expand the tree to generate children before DFS!
    # Pass current signature in memo to prevent going back to immediately previous state loops if any,
    # but strictly we just want to find path to goal.
    root.expand({state_signature(current_game_state.state)})

    # Note: dfs_solutions explores effectively.
    solutions = dfs_solutions(root, path=[current_game_state.state], moves=[])
    
    if not solutions:
        return jsonify({"success": False, "message": "No solution found from here!"})
    
    # Return the shortest solution (dfs might not return shortest first, but usually closest)
    # Actually BFS is better for shortest, DFS finds *a* solution.
    # functions.py implements DFS. We'll take the first one found or sort by length.
    solutions.sort(key=lambda x: len(x[1]))
    best_solution = solutions[0]
    
    path, moves = best_solution
    
    # Format for frontend
    readable_moves = moves
    
    return jsonify({
        "success": True,
        "moves": readable_moves
    })

if __name__ == '__main__':
    app.run(debug=True)
