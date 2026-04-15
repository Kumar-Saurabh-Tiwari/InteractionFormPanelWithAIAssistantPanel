import { useMemo, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';

import {
  addUserChatMessage,
  sendChatMessage,
} from '../features/interaction/interactionSlice';

function AssistantPanel() {
  const dispatch = useDispatch();
  const { chat, status, error, toolEvents } = useSelector((state) => state.interaction);
  const [text, setText] = useState('');

  const lastToolSummary = useMemo(() => {
    if (!toolEvents.length) return '';
    const names = toolEvents.map((event) => event.tool_name).join(', ');
    return `Tools used: ${names}`;
  }, [toolEvents]);

  const onSubmit = async (event) => {
    event.preventDefault();
    if (!text.trim() || status === 'loading') return;

    dispatch(addUserChatMessage(text.trim()));
    setText('');
    dispatch(sendChatMessage());
  };

  return (
    <aside className="panel panel-chat">
      <div className="assistant-header">
        <h2>AI Assistant</h2>
        <p>Log interaction details here via chat</p>
      </div>

      <div className="hint-box">
        Log interaction details here (e.g., "Met Dr. Smith, discussed Product-X efficacy, positive sentiment, shared brochure") or ask for help.
      </div>

      <div className="chat-stream">
        {chat.map((message, index) => (
          <div key={index} className={`chat-bubble ${message.role}`}>
            {message.content}
          </div>
        ))}
      </div>

      {lastToolSummary && <div className="success-box">Interaction logged successfully. {lastToolSummary}</div>}
      {error && <div className="error-box">{error}</div>}

      <form className="chat-input" onSubmit={onSubmit}>
        <input
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Describe interaction..."
        />
        <button className="primary" type="submit" disabled={status === 'loading'}>
          {status === 'loading' ? '...' : 'Log'}
        </button>
      </form>
    </aside>
  );
}

export default AssistantPanel;
