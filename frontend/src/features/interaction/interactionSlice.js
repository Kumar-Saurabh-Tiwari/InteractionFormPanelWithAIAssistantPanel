import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';

import { saveInteraction, sendAgentMessage } from './interactionApi';

const now = new Date();
const initialDate = now.toISOString().slice(0, 10);
const initialTime = now.toTimeString().slice(0, 5);

const initialState = {
  sessionId: null,
  draft: {
    hcp_name: '',
    interaction_type: 'Meeting',
    interaction_date: initialDate,
    interaction_time: initialTime,
    attendees: [],
    topics_discussed: '',
    materials_shared: [],
    samples_distributed: [],
    sentiment: 'Neutral',
    outcomes: '',
    follow_up_action: '',
  },
  chat: [
    {
      role: 'assistant',
      content:
        'Log interaction details here via chat. I will auto-populate the form and keep it synchronized.',
    },
  ],
  toolEvents: [],
  status: 'idle',
  error: null,
  saveState: 'idle',
  lastSavedId: null,
};

export const sendChatMessage = createAsyncThunk(
  'interaction/sendChatMessage',
  async (_, { getState }) => {
    const state = getState().interaction;
    const userMessage = state.chat[state.chat.length - 1].content;
    const response = await sendAgentMessage({
      message: userMessage,
      session_id: state.sessionId,
      draft: state.draft,
    });
    return response;
  }
);

export const saveCurrentInteraction = createAsyncThunk(
  'interaction/saveCurrentInteraction',
  async (_, { getState }) => {
    const state = getState().interaction;
    return saveInteraction({ draft: state.draft });
  }
);

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    addUserChatMessage(state, action) {
      state.chat.push({ role: 'user', content: action.payload });
      state.error = null;
    },
    clearDraft(state) {
      state.draft = {
        ...initialState.draft,
        interaction_date: new Date().toISOString().slice(0, 10),
        interaction_time: new Date().toTimeString().slice(0, 5),
      };
      state.chat = [initialState.chat[0]];
      state.toolEvents = [];
      state.sessionId = null;
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = 'succeeded';
        state.sessionId = action.payload.session_id;
        state.draft = action.payload.draft;
        state.toolEvents = action.payload.tool_events || [];
        state.chat.push({
          role: 'assistant',
          content: action.payload.assistant_message,
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.error.message || 'Could not get AI response';
      })
      .addCase(saveCurrentInteraction.pending, (state) => {
        state.saveState = 'loading';
      })
      .addCase(saveCurrentInteraction.fulfilled, (state, action) => {
        state.saveState = 'succeeded';
        state.lastSavedId = action.payload.id;
      })
      .addCase(saveCurrentInteraction.rejected, (state, action) => {
        state.saveState = 'failed';
        state.error = action.error.message || 'Could not save interaction';
      });
  },
});

export const { addUserChatMessage, clearDraft } = interactionSlice.actions;
export default interactionSlice.reducer;
