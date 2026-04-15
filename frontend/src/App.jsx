import InteractionFormPanel from './components/InteractionFormPanel';
import AssistantPanel from './components/AssistantPanel';

function App() {
  return (
    <div className="page-shell">
      <header className="top-bar">
        <h1>Log HCP Interaction</h1>
      </header>
      <main className="split-layout">
        <InteractionFormPanel />
        <AssistantPanel />
      </main>
    </div>
  );
}

export default App;
