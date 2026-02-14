document.addEventListener('DOMContentLoaded', () => {
    const boat = document.getElementById('boat');
    const westBank = document.getElementById('west-bank');
    const eastBank = document.getElementById('east-bank');
    const boatSlots = document.querySelector('.boat-slots');
    const sailBtn = document.getElementById('sail-btn');
    const resetBtn = document.getElementById('reset-btn');
    const helpBtn = document.getElementById('help-btn');
    const messageBox = document.getElementById('message-box');
    const gameMessage = document.getElementById('game-message');
    const closeMsg = document.getElementById('close-msg');

    // State
    let itemsInBoat = [];
    let boatLocation = 'east';
    let isMoving = false;
    let isGameOver = false;

    // Initialize Game
    init();

    function init() {
        console.log("Initializing game...");
        isGameOver = false;
        fetch('/api/reset', { method: 'POST' })
            .then(() => fetchState());
    }

    function fetchState() {
        fetch('/api/state')
            .then(res => res.json())
            .then(data => {
                renderState(data);
                checkButtons();
            });
    }

    function renderState(data) {
        boatLocation = data.boat_location;
        boat.setAttribute('data-location', boatLocation);

        // Clear everything
        westBank.innerHTML = '';
        eastBank.innerHTML = '';
        boatSlots.innerHTML = '';
        itemsInBoat = []; // Reset visual boat items

        const order = ['farmer', 'wolf', 'goat', 'cabbage'];

        // Render West
        data.west.sort((a, b) => order.indexOf(b) - order.indexOf(a)).forEach(item => createItem(item, westBank));

        // Render East
        data.east.sort((a, b) => order.indexOf(b) - order.indexOf(a)).forEach(item => createItem(item, eastBank));
    }

    function createItem(name, parent) {
        const tpl = document.getElementById('item-template');
        const clone = tpl.content.cloneNode(true);
        const el = clone.querySelector('.game-item');
        const img = clone.querySelector('img');

        img.src = `static/images/${name}.png`;
        el.dataset.name = name;
        el.onclick = () => handleItemClick(el, name);
        parent.appendChild(el);
    }

    function handleItemClick(el, name) {
        if (isMoving || isGameOver) return;

        const currentParent = el.parentElement;

        if (currentParent === boatSlots) {
            // Unload
            console.log(`Unloading ${name} from boat at ${boatLocation}`);
            const targetBank = boatLocation === 'east' ? eastBank : westBank;
            moveItem(el, targetBank);
            itemsInBoat = itemsInBoat.filter(i => i !== name);
        } else {
            // Load
            const itemSide = currentParent.id.includes('west') ? 'west' : 'east';

            if (itemSide !== boatLocation) {
                showMessage("The boat is on the other side!", false, 1500);
                return;
            }

            if (itemsInBoat.length >= 2) {
                showMessage("The boat is full!", false, 1500);
                return;
            }

            // AUTO-ENTER FARMER LOGIC
            if (name !== 'farmer' && !itemsInBoat.includes('farmer') && itemsInBoat.length === 0) {
                const farmerEl = Array.from(currentParent.children).find(child => child.dataset.name === 'farmer');
                if (farmerEl) {
                    console.log("Auto-boarding Farmer with " + name);
                    moveItem(farmerEl, boatSlots);
                    itemsInBoat.push('farmer');
                }
            }

            console.log(`Loading ${name} into boat`);
            moveItem(el, boatSlots);
            itemsInBoat.push(name);
        }

        checkButtons();
    }

    function moveItem(el, target) {
        target.appendChild(el);
    }

    function checkButtons() {
        // Block buttons if game is over
        if (isGameOver) {
            sailBtn.disabled = true;
            return;
        }

        const hasFarmerInBoat = itemsInBoat.includes('farmer');
        if (hasFarmerInBoat) {
            sailBtn.disabled = false;
        } else {
            const currentBankId = boatLocation === 'east' ? 'east-bank' : 'west-bank';
            const farmerOnBank = document.querySelector(`#${currentBankId} .game-item[data-name="farmer"]`);

            if (farmerOnBank && itemsInBoat.length < 2) {
                sailBtn.disabled = false;
            } else {
                sailBtn.disabled = true;
            }
        }
    }

    sailBtn.onclick = () => {
        if (isMoving || isGameOver) return; // Block input if game over

        // Auto-board Farmer if not present in boat
        if (!itemsInBoat.includes('farmer')) {
            const currentBankId = boatLocation === 'east' ? 'east-bank' : 'west-bank';
            const farmerEl = document.querySelector(`#${currentBankId} .game-item[data-name="farmer"]`);

            if (farmerEl) {
                if (itemsInBoat.length >= 2) {
                    showMessage("Boat full! Farmer cannot get in.", false, 2000);
                    return;
                }
                console.log("Auto-boarding Farmer to sail");
                moveItem(farmerEl, boatSlots);
                itemsInBoat.push('farmer');
            } else {
                return;
            }
        }

        isMoving = true;

        const newLocation = boatLocation === 'east' ? 'west' : 'east';
        boat.setAttribute('data-location', newLocation);

        setTimeout(() => {
            performMove();
        }, 1500);
    };

    function performMove() {
        fetch('/api/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ items: itemsInBoat })
        })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    renderState(data);

                    if (data.is_lost) {
                        isGameOver = true;
                        checkButtons(); // Update to disable button
                        showMessage("GAME OVER!\nSomething was eaten.\n(Click OK to Restart)", true);
                    } else if (data.is_finished) {
                        isGameOver = true;
                        checkButtons(); // Update to disable button
                        showMessage("VICTORY!\nYou crossed the river!\n(Click OK to Restart)", true);
                    }
                } else {
                    showMessage(`Error: ${data.error}`, false, 3000);
                    fetchState();
                }
                isMoving = false;
            })
            .catch(err => {
                console.error(err);
                isMoving = false;
            });
    }

    helpBtn.onclick = () => {
        if (isGameOver) return;
        showMessage("Thinking...", false);
        fetch('/api/hint')
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    const moves = data.moves.map((m, i) => `${i + 1}. ${m}`).join('\n');
                    showMessage(`Solution Steps:\n\n${moves}`);
                } else {
                    showMessage("No solution found from here!", false, 3000);
                }
            })
            .catch(err => {
                console.error(err);
                showMessage("Error getting help.", false, 3000);
            });
    };

    resetBtn.onclick = () => {
        if (isGameOver) return; // Block manual reset if waiting for OK
        init();
        showMessage("Game Reset", false, 1000);
    };

    closeMsg.onclick = () => {
        messageBox.classList.add('hidden');
        if (isGameOver) {
            init();
        }
    };

    function showMessage(msg, persist = false, timeout = 0) {
        gameMessage.textContent = msg;
        messageBox.classList.remove('hidden');

        if (timeout > 0 && !persist) {
            setTimeout(() => {
                messageBox.classList.add('hidden');
            }, timeout);
        }
    }

    // Keyboard controls
    window.addEventListener('keydown', (e) => {
        if (isGameOver) return; // Block keyboard entirely

        if (e.code === 'Space' || e.key === ' ') {
            if (!sailBtn.disabled && !isMoving) {
                sailBtn.click();
            }
        }
    });

});
