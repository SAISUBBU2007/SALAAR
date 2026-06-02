const socket = io();

socket.on('connect', () => {
    console.log('Salaar Engine Socket: Connected to game server architecture.');
});