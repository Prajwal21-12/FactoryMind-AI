
import { useFactoryStore } from "../store/factoryStore";
import type { Snapshot, Message } from "../types";

let socket: WebSocket | null = null;

export function connectLive() {
  if (socket && socket.readyState <= 1) return;

  const base = import.meta.env.VITE_API_URL;

  const wsBase = base
    ? base.replace(/^http/, "ws")
    : `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}`;

  socket = new WebSocket(`${wsBase}/ws/factory`);

  socket.onopen = () => {
    useFactoryStore.getState().setConnected(true);
  };

  socket.onclose = () => {
    useFactoryStore.getState().setConnected(false);
    setTimeout(connectLive, 2500);
  };

  socket.onerror = () => socket?.close();

  socket.onmessage = (event) => {
    const item = JSON.parse(event.data) as {
      kind: string;
      data?: Snapshot;
      message?: Message;
    };

    if (item.kind === "snapshot" && item.data) {
      useFactoryStore.getState().setSnapshot(item.data);
    }

    if (item.kind === "message" && item.message) {
      useFactoryStore.getState().addMessage(item.message);
    }
  };
}
