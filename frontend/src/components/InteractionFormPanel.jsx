import { useDispatch, useSelector } from 'react-redux';

import { clearDraft, saveCurrentInteraction } from '../features/interaction/interactionSlice';

const sentimentOptions = ['Positive', 'Neutral', 'Negative'];

function InteractionFormPanel() {
  const dispatch = useDispatch();
  const { draft, saveState, lastSavedId } = useSelector((state) => state.interaction);

  return (
    <section className="panel panel-form">
      <h2>Interaction Details</h2>

      <div className="grid two-col">
        <div className="field">
          <label>HCP Name</label>
          <input value={draft.hcp_name || ''} readOnly />
        </div>
        <div className="field">
          <label>Interaction Type</label>
          <input value={draft.interaction_type || ''} readOnly />
        </div>
      </div>

      <div className="grid two-col">
        <div className="field">
          <label>Date</label>
          <input type="date" value={draft.interaction_date || ''} readOnly />
        </div>
        <div className="field">
          <label>Time</label>
          <input type="time" value={draft.interaction_time || ''} readOnly />
        </div>
      </div>

      <div className="field">
        <label>Attendees</label>
        <input value={(draft.attendees || []).join(', ')} readOnly />
      </div>

      <div className="field">
        <label>Topics Discussed</label>
        <textarea value={draft.topics_discussed || ''} readOnly rows={4} />
      </div>

      <button className="inline-link" type="button" disabled>
        Summarize from Voice Note (Requires Consent)
      </button>

      <div className="section-block">
        <h3>Materials Shared / Samples Distributed</h3>

        <div className="field">
          <label>Materials Shared</label>
          <div className="input-with-button">
            <input value={(draft.materials_shared || []).join(', ')} readOnly />
            <button className="ghost mini" type="button" disabled>
              Search/Add
            </button>
          </div>
        </div>

        <div className="field">
          <label>Samples Distributed</label>
          <div className="input-with-button">
            <input
              value={
                (draft.samples_distributed || []).length
                  ? (draft.samples_distributed || []).join(', ')
                  : 'No samples added.'
              }
              readOnly
            />
            <button className="ghost mini" type="button" disabled>
              Add Sample
            </button>
          </div>
        </div>
      </div>

      <div className="field">
        <label>Observed/Inferred HCP Sentiment</label>
        <div className="sentiment-row">
          {sentimentOptions.map((option) => (
            <label className="sentiment-option" key={option}>
              <input type="radio" checked={(draft.sentiment || '').toLowerCase() === option.toLowerCase()} readOnly disabled />
              <span>{option}</span>
            </label>
          ))}
        </div>
      </div>

      <div className="field">
        <label>Outcomes</label>
        <textarea
          value={draft.outcomes || ''}
          placeholder="Key outcomes or agreements..."
          readOnly
          rows={3}
        />
      </div>

      <div className="field">
        <label>Follow-up Actions</label>
        <textarea
          value={draft.follow_up_action || ''}
          placeholder="Planned follow-up steps..."
          readOnly
          rows={3}
        />
      </div>

      <div className="form-actions">
        <button
          className="primary"
          onClick={() => dispatch(saveCurrentInteraction())}
          disabled={saveState === 'loading'}
        >
          {saveState === 'loading' ? 'Saving...' : 'Save Interaction'}
        </button>
        <button className="ghost" onClick={() => dispatch(clearDraft())}>
          New Interaction
        </button>
      </div>

      {lastSavedId && <p className="status-note">Saved as interaction ID {lastSavedId}</p>}
    </section>
  );
}

export default InteractionFormPanel;
