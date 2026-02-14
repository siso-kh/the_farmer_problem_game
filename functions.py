def state_signature(state_dict):
    return (frozenset(state_dict["east"]), frozenset(state_dict["west"]))


class State:
    initial_state = {"east": {"farmer", "goat", "cabbage", "wolf"}, "west": set()}
    final_state = {"east": set(), "west": {"farmer", "goat", "cabbage", "wolf"}}
    losing_conditions = [{"goat", "cabbage"}, {"wolf", "goat"},{"cabbage", "wolf","goat"}]

    def __init__(self, state):
        self.state = state

    def location(self):
        return "east" if "farmer" in self.state["east"] else "west"

    def is_wrong(self, memo):
        if state_signature(self.state) in memo:
            return True

        for side_name, side_content in self.state.items():
            if "farmer" not in side_content:
                for bad in self.losing_conditions:
                    if bad.issubset(side_content):
                        return True
        return False

    def is_finished(self):
        return self.state == self.final_state


class Tree:
    def __init__(self, state, move=None):
        self.state = state
        self.next = []
        self.move = move

    def get_new_state(self, direction, element):
        east = set(self.state.state["east"])
        west = set(self.state.state["west"])

        origin = east if direction == "west" else west
        dest = west if direction == "west" else east

        if "farmer" not in origin or (element != "farmer" and element not in origin):
            return None

        origin.remove("farmer")
        dest.add("farmer")

        if element != "farmer":
            origin.remove(element)
            dest.add(element)

        move_desc = f"farmer {'crosses alone' if element == 'farmer' else f'takes {element}'} to {direction}"
        return Tree(State({"east": east, "west": west}), move_desc)

    def expand(self, memo):
        if self.state.is_finished():
            return

        current_side = self.state.location()
        destination = "west" if current_side == "east" else "east"

        items_on_site = list(self.state.state[current_side])

        for element in items_on_site:
            child_node = self.get_new_state(destination, element)

            if child_node and not child_node.state.is_wrong(memo):
                new_memo = memo | {state_signature(child_node.state.state)}
                self.next.append(child_node)
                child_node.expand(new_memo)


def dfs_solutions(tree, path=None, moves=None):
    if path is None: path = [tree.state.state]
    if moves is None: moves = []

    if tree.state.is_finished():
        return [(path, moves)]

    all_paths = []
    for nxt in tree.next:
        res = dfs_solutions(nxt, path + [nxt.state.state], moves + [nxt.move])
        all_paths.extend(res)
    return all_paths


def represent_solutions(solutions):
    if not solutions:
        print("No solution found.")
        return
    for s_index, (path, moves) in enumerate(solutions, 1):
        print(f"\n--- Solution {s_index} ---")
        for i, state in enumerate(path):
            e = ", ".join(state["east"]) if state["east"] else "empty"
            w = ", ".join(state["west"]) if state["west"] else "empty"
            print(f"Step {i}: [E: {e}] | [W: {w}]")
            if i < len(moves):
                print(f"  >> {moves[i]}")


# Execution
def run():
    initial_map = State.initial_state
    head = Tree(State(initial_map))
    head.expand({state_signature(initial_map)})
    solutions = dfs_solutions(head)
    represent_solutions(solutions)


def play():
    # Use the existing State logic for consistency
    current_state = State(State.initial_state)

    print("Welcome! Help the farmer move the cabbage, goat, and wolf safely from East to West.")

    while True:
        e_side = current_state.state["east"]
        w_side = current_state.state["west"]
        print(f"\nEast: {e_side if e_side else '{}'}")
        print(f"West: {w_side if w_side else '{}'}")

        origin = current_state.location()
        destination = "west" if origin == "east" else "east"
        print(f"\nFarmer is at {origin}. Moving to {destination}.")

        print("Choose who to move: \n1: Goat \n2: Cabbage \n3: Wolf \n4: Farmer alone")

        choice = input("Choice: ")
        mapping = {"1": "goat", "2": "cabbage", "3": "wolf", "4": "farmer"}

        element = mapping.get(choice)
        if not element:
            print("Invalid choice!")
            continue

        temp_tree = Tree(current_state)
        new_node = temp_tree.get_new_state(destination, element)

        if new_node is None:
            print(f"!! Error: {element} is not on the {origin} side with the farmer!")
            continue

        current_state = new_node.state
        print(f"\nAction: {new_node.move}")

        if current_state.is_wrong(set()):
            print("OH NO! You left animals alone and they ate each other. YOU LOSE.")
            break
        elif current_state.is_finished():
            print("CONGRATULATIONS! You solved the puzzle!")
            break




if __name__ == "__main__":
    play()