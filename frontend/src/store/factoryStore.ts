
import { create } from "zustand";
import type { Snapshot, Machine, Message, Approval } from "../types";

type State = {
  snapshot: Snapshot | null;
  messages: Message[];
  approvals: Approval[];
  selected: Machine | null;
  connected: boolean;
  page: string;
  setSnapshot: (s: Snapshot) => void;
  setSelected: (m: Machine | null) => void;
  setPage: (p: string) => void;
  setConnected: (v: boolean) => void;
  addMessage: (m: Message) => void;
};

export const useFactoryStore = create<State>((set) => ({
  snapshot: null,
  messages: [],
  approvals: [],
  selected: null,
  connected: false,
  page: "Digital Twin",

  setSnapshot: (snapshot) =>
    set({ snapshot, approvals: snapshot.pending_approvals || [] }),

  setSelected: (selected) => set({ selected }),
  setPage: (page) => set({ page }),
  setConnected: (connected) => set({ connected }),

  addMessage: (m) =>
    set((s) => {
      const approvals = [...s.approvals];

      if (m.message_type === "approval_request") {
        const item = m.payload as unknown as Approval;

        if (!approvals.some((a) => a.approval_id === item.approval_id)) {
          approvals.unshift(item);
        }
      }

      if (
        m.message_type === "execution_result" ||
        m.message_type === "workflow_update"
      ) {
        const id = m.correlation_id;

        return {
          messages: [m, ...s.messages].slice(0, 100),
          approvals: approvals.filter((a) => a.approval_id !== id),
        };
      }

      return {
        messages: [m, ...s.messages].slice(0, 100),
        approvals,
      };
    }),
}));
