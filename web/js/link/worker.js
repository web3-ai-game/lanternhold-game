import { Room } from './room.js';
const room = new Room(m => postMessage(m)); onmessage = e => room.on(e.data);
